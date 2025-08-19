# 📦 TalentVelocity Installation Guide

This guide will walk you through setting up TalentVelocity Platform from scratch.

## 🎯 **Overview**

TalentVelocity supports multiple deployment methods:
1. **Docker Compose** (Recommended for testing/development)
2. **Kubernetes** (Recommended for production)
3. **Manual Installation** (Traditional server setup)

---

## ⚡ **Quick Start with Docker (5 minutes)**

### **Prerequisites:**
- Docker Desktop (Windows/Mac) or Docker Engine (Linux)
- Docker Compose
- 8GB RAM minimum, 16GB recommended
- 10GB free disk space

### **Step 1: Extract and Setup**
```bash
# Extract the purchased files
unzip TalentVelocity-Platform.zip
cd TalentVelocity-Platform

# Copy environment configuration
cp .env.example .env
```

### **Step 2: Configure Environment**
Edit `.env` file with your settings:
```bash
# Database Configuration
POSTGRES_DB=talentvelocity
POSTGRES_USER=talentuser
POSTGRES_PASSWORD=your_secure_password

# Redis Configuration
REDIS_URL=redis://redis:6379/0

# JWT Secret (Change this!)
JWT_SECRET=your_jwt_secret_key_change_this

# Email Configuration (Optional for demo)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

### **Step 3: Start Services**
```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### **Step 4: Initialize Database**
```bash
# Run database migrations
docker-compose exec backend-operate-i python -m alembic upgrade head

# Load sample data (optional)
docker-compose exec backend-operate-i python scripts/load_demo_data.py
```

### **Step 5: Access the Platform**
- **Main Application**: http://localhost:3000
- **Admin Panel**: http://localhost:3000/admin
- **API Documentation**: http://localhost:8001/docs

### **Default Login Credentials:**
- **Admin**: admin@demo.com / admin123
- **HR Manager**: hr@demo.com / hr123
- **Hiring Manager**: manager@demo.com / manager123

---

## 🏗️ **Production Deployment with Kubernetes**

### **Prerequisites:**
- Kubernetes cluster (1.20+)
- kubectl configured
- Helm 3.x (optional but recommended)
- Ingress controller (NGINX/Traefik)
- SSL certificates

### **Step 1: Prepare Namespace**
```bash
# Create namespace
kubectl create namespace talentvelocity

# Create secrets
kubectl create secret generic talentvelocity-secrets \
  --from-literal=postgres-password=your_secure_password \
  --from-literal=jwt-secret=your_jwt_secret \
  --from-literal=smtp-password=your_smtp_password \
  -n talentvelocity
```

### **Step 2: Deploy Database**
```bash
# Deploy PostgreSQL
kubectl apply -f deployment/kubernetes/postgres.yaml -n talentvelocity

# Deploy Redis
kubectl apply -f deployment/kubernetes/redis.yaml -n talentvelocity

# Wait for databases to be ready
kubectl wait --for=condition=ready pod -l app=postgres -n talentvelocity --timeout=300s
kubectl wait --for=condition=ready pod -l app=redis -n talentvelocity --timeout=300s
```

### **Step 3: Deploy Backend Services**
```bash
# Deploy all backend services
kubectl apply -f deployment/kubernetes/backend/ -n talentvelocity

# Check rollout status
kubectl rollout status deployment/backend-operate-i -n talentvelocity
kubectl rollout status deployment/backend-admin -n talentvelocity
```

### **Step 4: Deploy Frontend**
```bash
# Deploy frontend services
kubectl apply -f deployment/kubernetes/frontend/ -n talentvelocity

# Check rollout status
kubectl rollout status deployment/frontend-operate-i -n talentvelocity
```

### **Step 5: Configure Ingress**
```bash
# Deploy ingress (modify domain in file first)
kubectl apply -f deployment/kubernetes/ingress.yaml -n talentvelocity
```

### **Step 6: Initialize Production Database**
```bash
# Run migrations
kubectl exec deployment/backend-operate-i -n talentvelocity -- python -m alembic upgrade head

# Create admin user
kubectl exec deployment/backend-operate-i -n talentvelocity -- python scripts/create_admin_user.py
```

---

## 🖥️ **Manual Installation (Traditional Server)**

### **Prerequisites:**
- Ubuntu 20.04+ / CentOS 8+ / RHEL 8+
- Node.js 18+
- Python 3.9+
- PostgreSQL 13+
- Redis 6+
- NGINX (for reverse proxy)

### **Step 1: System Dependencies**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y python3.9 python3.9-venv python3-pip nodejs npm postgresql-13 redis-server nginx

# CentOS/RHEL
sudo dnf install -y python39 python39-pip nodejs npm postgresql13-server redis nginx
```

### **Step 2: Database Setup**
```bash
# PostgreSQL setup
sudo -u postgres createuser talentuser -P
sudo -u postgres createdb talentvelocity -O talentuser

# Redis setup
sudo systemctl enable redis
sudo systemctl start redis
```

### **Step 3: Backend Setup**
```bash
# Create application user
sudo useradd -m -s /bin/bash talentvelocity
sudo su - talentvelocity

# Extract source code
tar -xzf TalentVelocity-Platform.tar.gz
cd TalentVelocity-Platform

# Setup Python environment
python3.9 -m venv venv
source venv/bin/activate
pip install -r backend/shared/requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your database credentials

# Run migrations
cd backend/operate-i
python -m alembic upgrade head
```

### **Step 4: Frontend Setup**
```bash
# Install frontend dependencies
cd frontend/operate-i
npm install
npm run build

# Repeat for other frontend modules
cd ../admin && npm install && npm run build
cd ../originate && npm install && npm run build
# ... etc for all frontend modules
```

### **Step 5: Service Setup**
```bash
# Copy systemd service files
sudo cp deployment/systemd/*.service /etc/systemd/system/

# Enable and start services
sudo systemctl daemon-reload
sudo systemctl enable talentvelocity-*
sudo systemctl start talentvelocity-operate-i
sudo systemctl start talentvelocity-admin
# ... start all services
```

### **Step 6: NGINX Configuration**
```bash
# Copy NGINX config
sudo cp deployment/nginx/talentvelocity.conf /etc/nginx/sites-available/
sudo ln -s /etc/nginx/sites-available/talentvelocity.conf /etc/nginx/sites-enabled/

# Test and reload
sudo nginx -t
sudo systemctl reload nginx
```

---

## 🔧 **Configuration Options**

### **Environment Variables:**
```bash
# Application Settings
APP_NAME=TalentVelocity
APP_VERSION=1.0.0
DEBUG=false
LOG_LEVEL=INFO

# Database
DATABASE_URL=postgresql://user:pass@localhost/dbname
REDIS_URL=redis://localhost:6379/0

# Authentication
JWT_SECRET=your-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=30

# Email Settings
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_TLS=true
SMTP_USERNAME=your-email@domain.com
SMTP_PASSWORD=your-password

# File Storage
UPLOAD_DIR=/app/uploads
MAX_FILE_SIZE=10485760  # 10MB

# External Integrations
WORKDAY_API_URL=https://your-workday-instance.com
WORKDAY_CLIENT_ID=your-client-id
WORKDAY_CLIENT_SECRET=your-client-secret
```

### **Security Configuration:**
```bash
# Change all default passwords
# Generate strong JWT secret: openssl rand -hex 32
# Configure SSL certificates
# Set up firewall rules
# Enable audit logging
```

---

## 🧪 **Testing Your Installation**

### **Health Checks:**
```bash
# Check backend services
curl http://localhost:8001/health
curl http://localhost:8002/health
curl http://localhost:8003/health

# Check frontend
curl http://localhost:3000

# Check database connection
docker-compose exec postgres psql -U talentuser -d talentvelocity -c "SELECT version();"
```

### **Sample Data:**
```bash
# Load demo data for testing
docker-compose exec backend-operate-i python scripts/load_demo_data.py

# Create test users
docker-compose exec backend-operate-i python scripts/create_test_users.py
```

---

## 🚨 **Troubleshooting**

### **Common Issues:**

#### **Port Conflicts:**
```bash
# Check what's using ports
sudo netstat -tulpn | grep :3000
sudo netstat -tulpn | grep :8001

# Change ports in docker-compose.yml if needed
```

#### **Database Connection Issues:**
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Test connection
docker-compose exec postgres psql -U talentuser -d talentvelocity
```

#### **Memory Issues:**
```bash
# Check memory usage
docker stats

# Increase Docker memory limits (Docker Desktop settings)
# Or reduce services for development
```

#### **Permission Issues:**
```bash
# Fix file permissions
sudo chown -R $USER:$USER TalentVelocity-Platform
chmod +x deployment/scripts/*.sh
```

---

## 📞 **Getting Help**

### **Before Contacting Support:**
1. Check this troubleshooting section
2. Review error logs: `docker-compose logs -f [service-name]`
3. Ensure all prerequisites are met
4. Try the installation on a clean system

### **Support Channels:**
- **Email**: support@talentvelocity.com
- **Include**: Error messages, system info, steps to reproduce
- **Response Time**: 24-48 hours for installation issues

### **Community Resources:**
- **Forum**: https://community.talentvelocity.com
- **Documentation**: https://docs.talentvelocity.com
- **Video Guides**: https://tutorials.talentvelocity.com

---

## ✅ **Installation Complete!**

Once installed, continue with:
1. **[Customization Guide](CUSTOMIZATION-GUIDE.md)** - Brand and modify the platform
2. **[API Documentation](API-DOCUMENTATION.md)** - Integrate with other systems
3. **[Deployment Guide](DEPLOYMENT-GUIDE.md)** - Production deployment best practices

**Need help?** Contact our support team at support@talentvelocity.com
