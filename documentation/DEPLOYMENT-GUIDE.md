# 🚀 TalentVelocity Production Deployment Guide

Comprehensive guide for deploying TalentVelocity in production environments.

## 🎯 **Overview**

This guide covers production-ready deployments for:
- **Cloud platforms** (AWS, GCP, Azure)
- **Kubernetes clusters**
- **Traditional servers**
- **Hybrid environments**

---

## ☁️ **AWS Deployment**

### **Architecture Overview**
```
Internet → ALB → EKS Cluster → Services
                 ↓
            RDS + ElastiCache + S3
```

### **Prerequisites**
- AWS CLI configured
- kubectl installed
- eksctl installed
- Helm 3.x installed

### **Step 1: Create EKS Cluster**
```bash
# Create EKS cluster
eksctl create cluster \
  --name talentvelocity-prod \
  --region us-west-2 \
  --nodegroup-name workers \
  --node-type t3.large \
  --nodes 3 \
  --nodes-min 2 \
  --nodes-max 10 \
  --managed

# Configure kubectl
aws eks update-kubeconfig --region us-west-2 --name talentvelocity-prod
```

### **Step 2: Set Up Database Infrastructure**
```bash
# Create RDS PostgreSQL instance
aws rds create-db-instance \
  --db-instance-identifier talentvelocity-prod-db \
  --db-instance-class db.t3.large \
  --engine postgres \
  --engine-version 13.7 \
  --master-username talentuser \
  --master-user-password "YourSecurePassword123!" \
  --allocated-storage 100 \
  --storage-type gp2 \
  --vpc-security-group-ids sg-xxxxxxxx \
  --backup-retention-period 7 \
  --storage-encrypted

# Create ElastiCache Redis cluster
aws elasticache create-cache-cluster \
  --cache-cluster-id talentvelocity-prod-cache \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1 \
  --security-group-ids sg-xxxxxxxx
```

### **Step 3: Deploy Application**
```bash
# Create namespace and secrets
kubectl create namespace talentvelocity-prod

kubectl create secret generic app-secrets \
  --from-literal=database-url="postgresql://talentuser:password@rds-endpoint:5432/talentvelocity" \
  --from-literal=redis-url="redis://cache-endpoint:6379/0" \
  --from-literal=jwt-secret="your-jwt-secret" \
  -n talentvelocity-prod

# Deploy using Helm
helm install talentvelocity ./deployment/helm/talentvelocity \
  --namespace talentvelocity-prod \
  --values deployment/helm/values-prod.yaml
```

### **Step 4: Configure Load Balancer**
```yaml
# deployment/aws/alb-ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: talentvelocity-ingress
  annotations:
    kubernetes.io/ingress.class: alb
    alb.ingress.kubernetes.io/scheme: internet-facing
    alb.ingress.kubernetes.io/target-type: ip
    alb.ingress.kubernetes.io/certificate-arn: arn:aws:acm:us-west-2:123456789:certificate/xxx
spec:
  rules:
  - host: talentvelocity.yourcompany.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: frontend-service
            port:
              number: 80
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: api-gateway-service
            port:
              number: 8000
```

---

## 🔵 **Google Cloud Platform (GCP) Deployment**

### **Step 1: Create GKE Cluster**
```bash
# Set project and region
gcloud config set project your-project-id
gcloud config set compute/region us-central1

# Create GKE cluster
gcloud container clusters create talentvelocity-prod \
  --num-nodes=3 \
  --machine-type=n1-standard-2 \
  --enable-autorepair \
  --enable-autoupgrade \
  --enable-autoscaling \
  --min-nodes=2 \
  --max-nodes=10

# Get credentials
gcloud container clusters get-credentials talentvelocity-prod
```

### **Step 2: Set Up Cloud SQL and Redis**
```bash
# Create Cloud SQL PostgreSQL instance
gcloud sql instances create talentvelocity-prod-db \
  --database-version=POSTGRES_13 \
  --tier=db-custom-2-4096 \
  --region=us-central1 \
  --storage-size=100GB \
  --storage-type=SSD

# Set password
gcloud sql users set-password postgres \
  --instance=talentvelocity-prod-db \
  --password=YourSecurePassword123!

# Create database
gcloud sql databases create talentvelocity \
  --instance=talentvelocity-prod-db

# Create Redis instance
gcloud redis instances create talentvelocity-prod-cache \
  --size=1 \
  --region=us-central1 \
  --redis-version=redis_6_x
```

### **Step 3: Deploy Application**
```bash
# Deploy using kubectl
kubectl apply -f deployment/gcp/ -n talentvelocity-prod
```

---

## 🟦 **Azure Deployment**

### **Step 1: Create AKS Cluster**
```bash
# Create resource group
az group create --name TalentVelocityRG --location East US

# Create AKS cluster
az aks create \
  --resource-group TalentVelocityRG \
  --name talentvelocity-prod \
  --node-count 3 \
  --node-vm-size Standard_D2s_v3 \
  --enable-addons monitoring \
  --generate-ssh-keys

# Get credentials
az aks get-credentials --resource-group TalentVelocityRG --name talentvelocity-prod
```

### **Step 2: Set Up Azure Database and Cache**
```bash
# Create PostgreSQL server
az postgres server create \
  --resource-group TalentVelocityRG \
  --name talentvelocity-prod-db \
  --location East US \
  --admin-user talentuser \
  --admin-password YourSecurePassword123! \
  --sku-name GP_Gen5_2 \
  --storage-size 102400

# Create Redis cache
az redis create \
  --resource-group TalentVelocityRG \
  --name talentvelocity-prod-cache \
  --location East US \
  --sku Basic \
  --vm-size c0
```

---

## 🐳 **Docker Swarm Deployment**

### **Production Docker Compose**
```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  traefik:
    image: traefik:v2.9
    command:
      - --providers.docker=true
      - --providers.docker.exposedbydefault=false
      - --entrypoints.web.address=:80
      - --entrypoints.websecure.address=:443
      - --certificatesresolvers.myresolver.acme.email=admin@yourcompany.com
      - --certificatesresolvers.myresolver.acme.storage=/letsencrypt/acme.json
      - --certificatesresolvers.myresolver.acme.httpchallenge.entrypoint=web
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - letsencrypt:/letsencrypt
    deploy:
      placement:
        constraints: [node.role == manager]

  frontend-operate-i:
    image: talentvelocity/frontend-operate-i:latest
    deploy:
      replicas: 2
      update_config:
        parallelism: 1
        delay: 10s
      restart_policy:
        condition: on-failure
    labels:
      - traefik.enable=true
      - traefik.http.routers.frontend.rule=Host(`talentvelocity.yourcompany.com`)
      - traefik.http.routers.frontend.tls.certresolver=myresolver
      - traefik.http.services.frontend.loadbalancer.server.port=80

  backend-operate-i:
    image: talentvelocity/backend-operate-i:latest
    environment:
      - DATABASE_URL=postgresql://user:pass@postgres:5432/talentvelocity
      - REDIS_URL=redis://redis:6379/0
    deploy:
      replicas: 2
      update_config:
        parallelism: 1
        delay: 10s
      restart_policy:
        condition: on-failure
    labels:
      - traefik.enable=true
      - traefik.http.routers.api.rule=Host(`api.talentvelocity.yourcompany.com`)
      - traefik.http.routers.api.tls.certresolver=myresolver

  postgres:
    image: postgres:13
    environment:
      POSTGRES_DB: talentvelocity
      POSTGRES_USER: talentuser
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    deploy:
      placement:
        constraints: [node.role == manager]

  redis:
    image: redis:6-alpine
    volumes:
      - redis_data:/data
    deploy:
      placement:
        constraints: [node.role == manager]

volumes:
  postgres_data:
  redis_data:
  letsencrypt:
```

### **Deploy to Swarm**
```bash
# Initialize swarm (on manager node)
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.prod.yml talentvelocity
```

---

## 🖥️ **Traditional Server Deployment**

### **System Requirements**
- **OS**: Ubuntu 20.04 LTS / CentOS 8 / RHEL 8
- **CPU**: 8+ cores
- **RAM**: 16GB minimum, 32GB recommended
- **Storage**: 100GB+ SSD
- **Network**: 1Gbps connection

### **Installation Script**
```bash
#!/bin/bash
# production-install.sh

set -e

echo "🚀 Installing TalentVelocity Production Environment"

# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y \
    python3.9 python3.9-venv python3-pip \
    nodejs npm \
    postgresql-13 postgresql-contrib \
    redis-server \
    nginx \
    certbot python3-certbot-nginx \
    supervisor \
    fail2ban

# Create application user
sudo useradd -m -s /bin/bash talentvelocity
sudo mkdir -p /opt/talentvelocity
sudo chown talentvelocity:talentvelocity /opt/talentvelocity

# Setup application
sudo -u talentvelocity bash << 'EOF'
cd /opt/talentvelocity
tar -xzf ~/TalentVelocity-Platform.tar.gz
cd TalentVelocity-Platform

# Setup Python environment
python3.9 -m venv venv
source venv/bin/activate
pip install -r backend/shared/requirements.txt

# Setup environment
cp deployment/production/.env.production .env
chmod 600 .env

# Build frontend
for module in operate-i admin originate profile-manager operate-external; do
    cd frontend/$module
    npm install --production
    npm run build
    cd ../..
done

# Run database migrations
cd backend/operate-i
python -m alembic upgrade head
cd ../..
EOF

# Setup PostgreSQL
sudo -u postgres psql << 'EOF'
CREATE USER talentuser WITH PASSWORD 'YourSecurePassword123!';
CREATE DATABASE talentvelocity OWNER talentuser;
GRANT ALL PRIVILEGES ON DATABASE talentvelocity TO talentuser;
EOF

# Configure Supervisor
sudo cp deployment/supervisor/*.conf /etc/supervisor/conf.d/
sudo supervisorctl reread
sudo supervisorctl update

# Configure NGINX
sudo cp deployment/nginx/talentvelocity-prod.conf /etc/nginx/sites-available/
sudo ln -s /etc/nginx/sites-available/talentvelocity-prod.conf /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Setup SSL certificate
sudo certbot --nginx -d talentvelocity.yourcompany.com

# Configure fail2ban
sudo cp deployment/fail2ban/talentvelocity.conf /etc/fail2ban/jail.d/
sudo systemctl restart fail2ban

# Start services
sudo supervisorctl start all

echo "✅ TalentVelocity installation completed!"
echo "🌐 Access your platform at: https://talentvelocity.yourcompany.com"
```

---

## 🔒 **Security Hardening**

### **SSL/TLS Configuration**
```nginx
# /etc/nginx/sites-available/talentvelocity-prod.conf
server {
    listen 443 ssl http2;
    server_name talentvelocity.yourcompany.com;

    ssl_certificate /etc/letsencrypt/live/talentvelocity.yourcompany.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/talentvelocity.yourcompany.com/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    
    add_header Strict-Transport-Security "max-age=63072000" always;
    add_header X-Content-Type-Options nosniff;
    add_header X-Frame-Options DENY;
    add_header X-XSS-Protection "1; mode=block";
    
    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### **Firewall Configuration**
```bash
# UFW (Ubuntu)
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# For database server (separate server)
sudo ufw allow from 10.0.1.0/24 to any port 5432
```

### **Database Security**
```sql
-- PostgreSQL security hardening
ALTER SYSTEM SET ssl = on;
ALTER SYSTEM SET password_encryption = 'scram-sha-256';
ALTER SYSTEM SET log_connections = on;
ALTER SYSTEM SET log_disconnections = on;
ALTER SYSTEM SET log_checkpoints = on;
ALTER SYSTEM SET log_line_prefix = '%t [%p]: user=%u,db=%d,app=%a,client=%h ';

SELECT pg_reload_conf();
```

---

## 📊 **Monitoring & Logging**

### **Prometheus Configuration**
```yaml
# monitoring/prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'talentvelocity-backend'
    static_configs:
      - targets: ['localhost:8001', 'localhost:8002', 'localhost:8003']
    metrics_path: /metrics
    
  - job_name: 'postgresql'
    static_configs:
      - targets: ['localhost:9187']
      
  - job_name: 'redis'
    static_configs:
      - targets: ['localhost:9121']

  - job_name: 'nginx'
    static_configs:
      - targets: ['localhost:9113']
```

### **Grafana Dashboard**
```json
{
  "dashboard": {
    "title": "TalentVelocity Production Metrics",
    "panels": [
      {
        "title": "API Response Times",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))",
            "legendFormat": "95th percentile"
          }
        ]
      },
      {
        "title": "Database Connections",
        "type": "singlestat",
        "targets": [
          {
            "expr": "pg_stat_database_numbackends{datname=\"talentvelocity\"}"
          }
        ]
      }
    ]
  }
}
```

### **Centralized Logging (ELK Stack)**
```yaml
# docker-compose.monitoring.yml
version: '3.8'

services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:7.17.0
    environment:
      - discovery.type=single-node
      - "ES_JAVA_OPTS=-Xms512m -Xmx512m"
    volumes:
      - elasticsearch_data:/usr/share/elasticsearch/data

  logstash:
    image: docker.elastic.co/logstash/logstash:7.17.0
    volumes:
      - ./logstash.conf:/usr/share/logstash/pipeline/logstash.conf:ro
    depends_on:
      - elasticsearch

  kibana:
    image: docker.elastic.co/kibana/kibana:7.17.0
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
    ports:
      - "5601:5601"
    depends_on:
      - elasticsearch
```

---

## 🔄 **Backup & Disaster Recovery**

### **Database Backup Strategy**
```bash
#!/bin/bash
# backup-database.sh

BACKUP_DIR="/opt/backups/postgresql"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="talentvelocity_$DATE.sql.gz"

# Create backup directory
mkdir -p $BACKUP_DIR

# Create database backup
pg_dump -h localhost -U talentuser -d talentvelocity | gzip > "$BACKUP_DIR/$BACKUP_FILE"

# Upload to S3 (optional)
aws s3 cp "$BACKUP_DIR/$BACKUP_FILE" s3://your-backup-bucket/database/

# Keep only last 30 days of backups locally
find $BACKUP_DIR -name "talentvelocity_*.sql.gz" -mtime +30 -delete

echo "Backup completed: $BACKUP_FILE"
```

### **Application Backup**
```bash
#!/bin/bash
# backup-application.sh

BACKUP_DIR="/opt/backups/application"
DATE=$(date +%Y%m%d_%H%M%S)

# Backup application files
tar -czf "$BACKUP_DIR/app_$DATE.tar.gz" \
  /opt/talentvelocity/TalentVelocity-Platform \
  /etc/nginx/sites-available/talentvelocity-prod.conf \
  /etc/supervisor/conf.d/talentvelocity-*.conf

# Upload to S3
aws s3 cp "$BACKUP_DIR/app_$DATE.tar.gz" s3://your-backup-bucket/application/
```

### **Automated Backup Crontab**
```bash
# Add to crontab: crontab -e
# Daily database backup at 2 AM
0 2 * * * /opt/scripts/backup-database.sh >> /var/log/backup.log 2>&1

# Weekly application backup on Sundays at 3 AM
0 3 * * 0 /opt/scripts/backup-application.sh >> /var/log/backup.log 2>&1
```

---

## 🚀 **Performance Optimization**

### **Application-Level Optimizations**
```python
# backend/shared/config/production.py
class ProductionConfig:
    # Database connection pooling
    DATABASE_POOL_SIZE = 20
    DATABASE_MAX_OVERFLOW = 30
    DATABASE_POOL_TIMEOUT = 30
    DATABASE_POOL_RECYCLE = 3600
    
    # Redis configuration
    REDIS_CONNECTION_POOL_SIZE = 50
    REDIS_SOCKET_TIMEOUT = 30
    
    # API rate limiting
    RATELIMIT_STORAGE_URL = "redis://redis:6379/1"
    RATELIMIT_DEFAULT = "1000/hour"
    
    # Caching
    CACHE_TYPE = "redis"
    CACHE_DEFAULT_TIMEOUT = 300
```

### **Database Optimization**
```sql
-- PostgreSQL performance tuning
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
ALTER SYSTEM SET checkpoint_completion_target = 0.9;
ALTER SYSTEM SET wal_buffers = '16MB';
ALTER SYSTEM SET default_statistics_target = 100;

SELECT pg_reload_conf();

-- Create indexes for performance
CREATE INDEX CONCURRENTLY idx_candidates_status ON candidates(status);
CREATE INDEX CONCURRENTLY idx_candidates_skills ON candidates USING GIN(skills);
CREATE INDEX CONCURRENTLY idx_interviews_date ON interviews(scheduled_time);
```

---

## 📈 **Scaling Strategies**

### **Horizontal Scaling with Load Balancer**
```yaml
# kubernetes/horizontal-pod-autoscaler.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: backend-operate-i-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: backend-operate-i
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### **Database Scaling (Read Replicas)**
```bash
# Create read replica for reports and analytics
aws rds create-db-instance-read-replica \
  --db-instance-identifier talentvelocity-prod-readonly \
  --source-db-instance-identifier talentvelocity-prod-db \
  --db-instance-class db.t3.large
```

---

## 🆘 **Troubleshooting Production Issues**

### **Common Issues & Solutions**

#### **High Memory Usage**
```bash
# Check memory usage
free -h
docker stats

# Analyze application memory
ps aux --sort=-%mem | head

# Restart services if needed
sudo supervisorctl restart talentvelocity-backend-operate-i
```

#### **Database Connection Issues**
```bash
# Check PostgreSQL connections
sudo -u postgres psql -c "SELECT count(*) FROM pg_stat_activity;"

# Check for long-running queries
sudo -u postgres psql -c "SELECT query, state, query_start FROM pg_stat_activity WHERE state = 'active';"

# Kill problematic queries
sudo -u postgres psql -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE state = 'active' AND query_start < NOW() - INTERVAL '5 minutes';"
```

#### **SSL Certificate Renewal**
```bash
# Check certificate expiry
openssl x509 -in /etc/letsencrypt/live/talentvelocity.yourcompany.com/cert.pem -text -noout | grep "Not After"

# Renew certificate
sudo certbot renew --dry-run
sudo certbot renew
sudo nginx -s reload
```

---

## 📞 **Production Support**

### **Emergency Contacts**
- **Critical Issues**: emergency@talentvelocity.com
- **Production Support**: production@talentvelocity.com  
- **24/7 Hotline**: +1-555-TALENT-1 (Enterprise customers only)

### **Monitoring Alerts**
- **Response Time > 5s**: Critical
- **Error Rate > 5%**: Critical
- **Database Connection Failures**: Critical
- **SSL Certificate Expiring < 7 days**: Warning

### **Maintenance Windows**
- **Scheduled**: Sundays 2:00 AM - 4:00 AM UTC
- **Emergency**: As needed with 1-hour notice
- **Notifications**: Via email and Slack integration

---

**🎉 Production Deployment Complete!**

Your TalentVelocity platform is now running in a production-ready environment with:
- ✅ High availability and scalability
- ✅ Security hardening and SSL encryption
- ✅ Comprehensive monitoring and alerting
- ✅ Automated backups and disaster recovery
- ✅ Performance optimization and caching

For ongoing support and optimization, contact our production team at production@talentvelocity.com
