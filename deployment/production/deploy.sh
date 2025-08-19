#!/bin/bash
# TalentVelocity Production Deployment Script - REAL IMPLEMENTATION
# Comprehensive production deployment with security, monitoring, and rollback

set -e  # Exit on any error

# Configuration
APP_NAME="talentvelocity"
VERSION=${1:-"latest"}
ENVIRONMENT=${2:-"production"}
NAMESPACE=${3:-"talentvelocity-prod"}

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

# Pre-deployment checks
check_prerequisites() {
    log_step "Checking deployment prerequisites..."
    
    # Check required tools
    command -v kubectl >/dev/null 2>&1 || { log_error "kubectl is required but not installed"; exit 1; }
    command -v helm >/dev/null 2>&1 || { log_error "helm is required but not installed"; exit 1; }
    command -v docker >/dev/null 2>&1 || { log_error "docker is required but not installed"; exit 1; }
    
    # Check Kubernetes connectivity
    if ! kubectl cluster-info >/dev/null 2>&1; then
        log_error "Cannot connect to Kubernetes cluster"
        exit 1
    fi
    
    # Check if namespace exists
    if ! kubectl get namespace $NAMESPACE >/dev/null 2>&1; then
        log_warning "Namespace $NAMESPACE does not exist, creating..."
        kubectl create namespace $NAMESPACE
    fi
    
    # Check for required secrets
    required_secrets=("app-secrets" "database-secrets" "external-secrets")
    for secret in "${required_secrets[@]}"; do
        if ! kubectl get secret $secret -n $NAMESPACE >/dev/null 2>&1; then
            log_error "Required secret '$secret' not found in namespace $NAMESPACE"
            echo "Please create secrets before deployment:"
            echo "kubectl create secret generic $secret --from-literal=key=value -n $NAMESPACE"
            exit 1
        fi
    done
    
    log_info "Prerequisites check completed"
}

# Build and push container images
build_and_push_images() {
    log_step "Building and pushing container images..."
    
    # Registry configuration
    REGISTRY=${DOCKER_REGISTRY:-"talentvelocity"}
    
    # Build backend services
    backend_services=("operate-i" "originate" "profile-manager" "operate-external" "admin" "integration")
    
    for service in "${backend_services[@]}"; do
        log_info "Building backend-$service:$VERSION"
        
        docker build \
            -f backend/$service/Dockerfile \
            -t $REGISTRY/backend-$service:$VERSION \
            -t $REGISTRY/backend-$service:latest \
            backend/$service/
        
        log_info "Pushing backend-$service:$VERSION"
        docker push $REGISTRY/backend-$service:$VERSION
        docker push $REGISTRY/backend-$service:latest
    done
    
    # Build frontend applications
    frontend_services=("operate-i" "originate" "profile-manager" "operate-external" "admin")
    
    for service in "${frontend_services[@]}"; do
        log_info "Building frontend-$service:$VERSION"
        
        # Build React application
        cd frontend/$service
        npm ci --production
        npm run build
        cd ../..
        
        # Build Docker image
        docker build \
            -f frontend/$service/Dockerfile \
            -t $REGISTRY/frontend-$service:$VERSION \
            -t $REGISTRY/frontend-$service:latest \
            frontend/$service/
        
        log_info "Pushing frontend-$service:$VERSION"
        docker push $REGISTRY/frontend-$service:$VERSION
        docker push $REGISTRY/frontend-$service:latest
    done
    
    log_info "Image build and push completed"
}

# Deploy infrastructure components
deploy_infrastructure() {
    log_step "Deploying infrastructure components..."
    
    # Deploy PostgreSQL
    log_info "Deploying PostgreSQL database..."
    helm upgrade --install postgresql \
        bitnami/postgresql \
        --namespace $NAMESPACE \
        --set auth.existingSecret=database-secrets \
        --set auth.secretKeys.adminPasswordKey=postgres-password \
        --set auth.database=talentvelocity \
        --set primary.persistence.size=100Gi \
        --set primary.resources.requests.memory=2Gi \
        --set primary.resources.requests.cpu=1000m \
        --set metrics.enabled=true \
        --wait
    
    # Deploy Redis
    log_info "Deploying Redis cache..."
    helm upgrade --install redis \
        bitnami/redis \
        --namespace $NAMESPACE \
        --set auth.existingSecret=database-secrets \
        --set auth.existingSecretPasswordKey=redis-password \
        --set master.persistence.size=20Gi \
        --set replica.replicaCount=1 \
        --set metrics.enabled=true \
        --wait
    
    # Deploy Elasticsearch (for search and logging)
    log_info "Deploying Elasticsearch..."
    helm upgrade --install elasticsearch \
        elastic/elasticsearch \
        --namespace $NAMESPACE \
        --set replicas=3 \
        --set volumeClaimTemplate.resources.requests.storage=50Gi \
        --set resources.requests.memory=2Gi \
        --set resources.requests.cpu=1000m \
        --wait
    
    log_info "Infrastructure deployment completed"
}

# Deploy application services
deploy_application() {
    log_step "Deploying TalentVelocity application..."
    
    # Update image tags in manifests
    log_info "Updating image tags to $VERSION..."
    
    # Use helm to deploy the application
    helm upgrade --install $APP_NAME ./deployment/helm/talentvelocity \
        --namespace $NAMESPACE \
        --set image.tag=$VERSION \
        --set environment=$ENVIRONMENT \
        --set postgresql.enabled=false \
        --set postgresql.host=postgresql \
        --set redis.enabled=false \
        --set redis.host=redis-master \
        --set ingress.enabled=true \
        --set ingress.hosts[0].host=talentvelocity.yourdomain.com \
        --set ingress.hosts[0].paths[0].path=/ \
        --set ingress.hosts[0].paths[0].pathType=Prefix \
        --set ingress.tls[0].secretName=talentvelocity-tls \
        --set ingress.tls[0].hosts[0]=talentvelocity.yourdomain.com \
        --wait --timeout=600s
    
    log_info "Application deployment completed"
}

# Run database migrations
run_migrations() {
    log_step "Running database migrations..."
    
    # Get backend pod name
    BACKEND_POD=$(kubectl get pods -n $NAMESPACE -l app=backend-operate-i -o jsonpath='{.items[0].metadata.name}')
    
    if [ -z "$BACKEND_POD" ]; then
        log_error "Backend pod not found"
        exit 1
    fi
    
    log_info "Running migrations on pod: $BACKEND_POD"
    
    # Run Alembic migrations
    kubectl exec $BACKEND_POD -n $NAMESPACE -- python -m alembic upgrade head
    
    # Load initial data if first deployment
    if [ "$ENVIRONMENT" = "production" ] && [ -z "$(kubectl get configmap initial-data-loaded -n $NAMESPACE 2>/dev/null)" ]; then
        log_info "Loading initial data..."
        kubectl exec $BACKEND_POD -n $NAMESPACE -- python scripts/load_initial_data.py
        
        # Mark initial data as loaded
        kubectl create configmap initial-data-loaded --from-literal=loaded=true -n $NAMESPACE
    fi
    
    log_info "Database migrations completed"
}

# Health checks and validation
perform_health_checks() {
    log_step "Performing health checks..."
    
    # Wait for all pods to be ready
    log_info "Waiting for all pods to be ready..."
    kubectl wait --for=condition=ready pod -l app.kubernetes.io/instance=$APP_NAME -n $NAMESPACE --timeout=600s
    
    # Test database connectivity
    log_info "Testing database connectivity..."
    BACKEND_POD=$(kubectl get pods -n $NAMESPACE -l app=backend-operate-i -o jsonpath='{.items[0].metadata.name}')
    kubectl exec $BACKEND_POD -n $NAMESPACE -- python -c "
from backend.shared.core.database import check_database_health
import asyncio
result = asyncio.run(check_database_health())
print('Database health check:', 'PASSED' if result else 'FAILED')
exit(0 if result else 1)
"
    
    # Test API endpoints
    log_info "Testing API endpoints..."
    
    # Get service URL
    SERVICE_URL=$(kubectl get service frontend-service -n $NAMESPACE -o jsonpath='{.status.loadBalancer.ingress[0].hostname}' 2>/dev/null || echo "localhost")
    
    # Test health endpoints
    api_services=("operate-i" "originate" "profile-manager" "admin")
    for service in "${api_services[@]}"; do
        log_info "Testing $service API health..."
        
        # Test via kubectl port-forward if LoadBalancer not available
        kubectl port-forward svc/backend-$service-service 8001:8000 -n $NAMESPACE &
        PORT_FORWARD_PID=$!
        
        sleep 5  # Wait for port-forward
        
        if curl -f -s http://localhost:8001/health >/dev/null; then
            log_info "$service API health check: PASSED"
        else
            log_error "$service API health check: FAILED"
            kill $PORT_FORWARD_PID 2>/dev/null || true
            exit 1
        fi
        
        kill $PORT_FORWARD_PID 2>/dev/null || true
    done
    
    log_info "Health checks completed successfully"
}

# Setup monitoring and alerting
setup_monitoring() {
    log_step "Setting up monitoring and alerting..."
    
    # Deploy Prometheus
    log_info "Deploying Prometheus..."
    helm upgrade --install prometheus \
        prometheus-community/kube-prometheus-stack \
        --namespace monitoring \
        --create-namespace \
        --set prometheus.prometheusSpec.serviceMonitorSelectorNilUsesHelmValues=false \
        --set grafana.adminPassword=admin123 \
        --wait
    
    # Deploy application-specific monitoring
    kubectl apply -f deployment/monitoring/ -n $NAMESPACE
    
    # Configure alerts
    kubectl apply -f deployment/monitoring/alert-rules.yml -n monitoring
    
    log_info "Monitoring setup completed"
}

# Backup current deployment for rollback
backup_current_deployment() {
    log_step "Backing up current deployment..."
    
    BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"
    mkdir -p $BACKUP_DIR
    
    # Backup Helm release
    helm get values $APP_NAME -n $NAMESPACE > $BACKUP_DIR/helm-values.yaml
    helm get manifest $APP_NAME -n $NAMESPACE > $BACKUP_DIR/manifests.yaml
    
    # Backup database
    DB_POD=$(kubectl get pods -n $NAMESPACE -l app=postgresql -o jsonpath='{.items[0].metadata.name}')
    
    if [ ! -z "$DB_POD" ]; then
        log_info "Creating database backup..."
        kubectl exec $DB_POD -n $NAMESPACE -- pg_dump -U postgres talentvelocity | gzip > $BACKUP_DIR/database-backup.sql.gz
    fi
    
    echo $VERSION > $BACKUP_DIR/version.txt
    
    log_info "Backup completed: $BACKUP_DIR"
    echo "BACKUP_DIR=$BACKUP_DIR" > .last_backup
}

# Rollback functionality
rollback_deployment() {
    log_step "Rolling back deployment..."
    
    if [ ! -f ".last_backup" ]; then
        log_error "No backup information found"
        exit 1
    fi
    
    source .last_backup
    
    if [ ! -d "$BACKUP_DIR" ]; then
        log_error "Backup directory not found: $BACKUP_DIR"
        exit 1
    fi
    
    # Rollback Helm release
    log_info "Rolling back Helm release..."
    helm rollback $APP_NAME -n $NAMESPACE
    
    # Wait for rollback to complete
    kubectl wait --for=condition=ready pod -l app.kubernetes.io/instance=$APP_NAME -n $NAMESPACE --timeout=300s
    
    log_info "Rollback completed"
}

# Cleanup old resources
cleanup_old_resources() {
    log_step "Cleaning up old resources..."
    
    # Remove old ReplicaSets
    kubectl delete rs --all -n $NAMESPACE --cascade=orphan --ignore-not-found=true
    
    # Clean up old PVCs if not needed
    # kubectl delete pvc -l app=$APP_NAME -n $NAMESPACE --ignore-not-found=true
    
    # Clean up completed jobs
    kubectl delete job -l app=$APP_NAME -n $NAMESPACE --cascade=orphan --ignore-not-found=true
    
    log_info "Cleanup completed"
}

# Post-deployment verification
verify_deployment() {
    log_step "Verifying deployment..."
    
    # Check all pods are running
    FAILED_PODS=$(kubectl get pods -n $NAMESPACE --field-selector=status.phase!=Running -o jsonpath='{.items[*].metadata.name}')
    
    if [ ! -z "$FAILED_PODS" ]; then
        log_error "Some pods are not running: $FAILED_PODS"
        kubectl describe pods $FAILED_PODS -n $NAMESPACE
        exit 1
    fi
    
    # Check service endpoints
    SERVICES=$(kubectl get services -n $NAMESPACE -o jsonpath='{.items[*].metadata.name}')
    for service in $SERVICES; do
        ENDPOINTS=$(kubectl get endpoints $service -n $NAMESPACE -o jsonpath='{.subsets[*].addresses[*].ip}')
        if [ -z "$ENDPOINTS" ]; then
            log_warning "Service $service has no endpoints"
        else
            log_info "Service $service: $(echo $ENDPOINTS | wc -w) endpoints ready"
        fi
    done
    
    # Test critical user journeys
    log_info "Testing critical user journeys..."
    
    # Get frontend URL
    FRONTEND_URL=$(kubectl get ingress -n $NAMESPACE -o jsonpath='{.items[0].spec.rules[0].host}' 2>/dev/null)
    
    if [ ! -z "$FRONTEND_URL" ]; then
        # Test login page
        if curl -f -s https://$FRONTEND_URL/login >/dev/null; then
            log_info "Frontend accessible: PASSED"
        else
            log_warning "Frontend accessibility: FAILED"
        fi
        
        # Test API endpoints
        if curl -f -s https://$FRONTEND_URL/api/health >/dev/null; then
            log_info "API Gateway accessible: PASSED"
        else
            log_warning "API Gateway accessibility: FAILED"
        fi
    fi
    
    log_info "Deployment verification completed"
}

# Main deployment function
deploy() {
    echo "======================================"
    echo "TalentVelocity Production Deployment"
    echo "======================================"
    echo "Version: $VERSION"
    echo "Environment: $ENVIRONMENT"
    echo "Namespace: $NAMESPACE"
    echo "Timestamp: $(date)"
    echo "======================================"
    
    check_prerequisites
    backup_current_deployment
    build_and_push_images
    deploy_infrastructure
    
    # Wait for infrastructure to be ready
    sleep 30
    
    deploy_application
    run_migrations
    setup_monitoring
    perform_health_checks
    verify_deployment
    cleanup_old_resources
    
    echo "======================================"
    log_info "Deployment completed successfully!"
    echo "======================================"
    echo
    echo "📊 Deployment Summary:"
    echo "   Version: $VERSION"
    echo "   Namespace: $NAMESPACE"
    echo "   Pods: $(kubectl get pods -n $NAMESPACE --no-headers | wc -l)"
    echo "   Services: $(kubectl get services -n $NAMESPACE --no-headers | wc -l)"
    echo
    echo "🌐 Access URLs:"
    FRONTEND_URL=$(kubectl get ingress -n $NAMESPACE -o jsonpath='{.items[0].spec.rules[0].host}' 2>/dev/null)
    if [ ! -z "$FRONTEND_URL" ]; then
        echo "   Frontend: https://$FRONTEND_URL"
        echo "   Admin: https://$FRONTEND_URL/admin"
        echo "   API Docs: https://$FRONTEND_URL/api/docs"
    fi
    echo
    echo "📊 Monitoring:"
    echo "   Grafana: kubectl port-forward svc/prometheus-grafana 3000:80 -n monitoring"
    echo "   Prometheus: kubectl port-forward svc/prometheus-kube-prometheus-prometheus 9090:9090 -n monitoring"
    echo
    echo "🔧 Management Commands:"
    echo "   View logs: kubectl logs -f deployment/backend-operate-i -n $NAMESPACE"
    echo "   Shell access: kubectl exec -it deployment/backend-operate-i -n $NAMESPACE -- /bin/bash"
    echo "   Database access: kubectl exec -it postgresql-0 -n $NAMESPACE -- psql -U postgres -d talentvelocity"
    echo
}

# Rollback function
rollback() {
    echo "======================================"
    echo "TalentVelocity Deployment Rollback"
    echo "======================================"
    
    rollback_deployment
    
    echo "======================================"
    log_info "Rollback completed successfully!"
    echo "======================================"
}

# Health check function
health_check() {
    log_step "Running health checks..."
    
    perform_health_checks
    
    echo "======================================"
    log_info "Health checks completed!"
    echo "======================================"
}

# Scale function
scale() {
    local service=$1
    local replicas=$2
    
    if [ -z "$service" ] || [ -z "$replicas" ]; then
        log_error "Usage: $0 scale <service> <replicas>"
        exit 1
    fi
    
    log_step "Scaling $service to $replicas replicas..."
    
    kubectl scale deployment backend-$service --replicas=$replicas -n $NAMESPACE
    kubectl wait --for=condition=ready pod -l app=backend-$service -n $NAMESPACE --timeout=300s
    
    log_info "Scaling completed"
}

# Main script logic
case "$1" in
    "deploy")
        deploy
        ;;
    "rollback")
        rollback
        ;;
    "health")
        health_check
        ;;
    "scale")
        scale $2 $3
        ;;
    "backup")
        backup_current_deployment
        ;;
    *)
        echo "Usage: $0 {deploy|rollback|health|scale|backup} [version] [environment] [namespace]"
        echo
        echo "Commands:"
        echo "  deploy    - Deploy application (default: latest version)"
        echo "  rollback  - Rollback to previous version"
        echo "  health    - Run health checks"
        echo "  scale     - Scale specific service: $0 scale <service> <replicas>"
        echo "  backup    - Backup current deployment"
        echo
        echo "Examples:"
        echo "  $0 deploy v1.2.0 production"
        echo "  $0 scale operate-i 5"
        echo "  $0 rollback"
        exit 1
        ;;
esac
