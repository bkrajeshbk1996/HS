# 🛠️ TalentVelocity Troubleshooting Guide

Common issues and solutions for TalentVelocity Platform.

## 🎯 **Quick Diagnostics**

### **System Health Check**
```bash
# Run comprehensive health check
./scripts/health-check.sh

# Quick service status
docker-compose ps
# or
kubectl get pods -n talentvelocity

# Check logs for errors
docker-compose logs -f --tail=100
# or  
kubectl logs -f deployment/backend-operate-i -n talentvelocity
```

---

## 🐳 **Docker & Container Issues**

### **❌ Container Won't Start**

#### **Symptoms:**
- Services show as "Restarting" or "Exited"
- Application not accessible via browser

#### **Diagnosis:**
```bash
# Check container status
docker-compose ps

# View container logs
docker-compose logs [service-name]

# Check system resources
docker system df
free -h
```

#### **Common Solutions:**

**1. Port Conflicts:**
```bash
# Find what's using the port
sudo netstat -tulpn | grep :3000
sudo lsof -i :3000

# Change port in docker-compose.yml
ports:
  - "3001:3000"  # Use different external port
```

**2. Memory Issues:**
```bash
# Increase Docker memory limit (Docker Desktop)
# Settings → Resources → Memory → 8GB+

# Or reduce services for development
docker-compose up frontend-operate-i backend-operate-i postgres redis
```

**3. Permission Issues:**
```bash
# Fix file permissions
sudo chown -R $USER:$USER ./
chmod +x scripts/*.sh

# Reset Docker volumes
docker-compose down -v
docker-compose up -d
```

---

## 🗄️ **Database Issues**

### **❌ Database Connection Failed**

#### **Symptoms:**
- "Connection refused" errors
- Backend services failing to start
- API returning 500 errors

#### **Diagnosis:**
```bash
# Check if PostgreSQL is running
docker-compose ps postgres
# or
systemctl status postgresql

# Test direct connection
docker-compose exec postgres psql -U talentuser -d talentvelocity
# or
psql -h localhost -U talentuser -d talentvelocity
```

#### **Solutions:**

**1. PostgreSQL Not Running:**
```bash
# Start PostgreSQL
docker-compose up -d postgres
# or
sudo systemctl start postgresql

# Check logs
docker-compose logs postgres
# or
sudo journalctl -u postgresql
```

**2. Wrong Credentials:**
```bash
# Check .env file
cat .env | grep DATABASE

# Reset database password (Docker)
docker-compose down
docker volume rm $(docker volume ls -q | grep postgres)
docker-compose up -d postgres

# Reset database password (System)
sudo -u postgres psql -c "ALTER USER talentuser PASSWORD 'newpassword';"
```

**3. Database Doesn't Exist:**
```bash
# Create database
docker-compose exec postgres psql -U talentuser -c "CREATE DATABASE talentvelocity;"
# or
sudo -u postgres createdb talentvelocity -O talentuser

# Run migrations
docker-compose exec backend-operate-i python -m alembic upgrade head
```

### **❌ Migration Errors**

#### **Symptoms:**
- "Table doesn't exist" errors
- Schema-related errors in logs

#### **Solutions:**
```bash
# Check migration status
docker-compose exec backend-operate-i python -m alembic current

# Run migrations manually
docker-compose exec backend-operate-i python -m alembic upgrade head

# Reset database (CAUTION: Loses all data)
docker-compose exec postgres dropdb -U talentuser talentvelocity
docker-compose exec postgres createdb -U talentuser talentvelocity
docker-compose exec backend-operate-i python -m alembic upgrade head
```

---

## 🌐 **Frontend Issues**

### **❌ Frontend Not Loading**

#### **Symptoms:**
- White screen or "This site can't be reached"
- 404 errors for static assets

#### **Diagnosis:**
```bash
# Check frontend service
curl http://localhost:3000
curl http://localhost:3000/health

# Check frontend logs
docker-compose logs frontend-operate-i

# Check if built correctly
ls -la frontend/operate-i/build/
```

#### **Solutions:**

**1. Build Issues:**
```bash
# Rebuild frontend
cd frontend/operate-i
rm -rf node_modules package-lock.json
npm install
npm run build

# Or rebuild in Docker
docker-compose build frontend-operate-i --no-cache
docker-compose up -d frontend-operate-i
```

**2. Environment Configuration:**
```bash
# Check environment variables
cd frontend/operate-i
cat .env.local

# Update API endpoint
echo "REACT_APP_API_URL=http://localhost:8001" > .env.local
npm start
```

**3. CORS Issues:**
```bash
# Check browser console for CORS errors
# Update backend CORS settings in backend/shared/core/config.py

CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:3001",
    "https://yourdomain.com"
]
```

---

## 🔗 **API Issues**

### **❌ API Endpoints Not Working**

#### **Symptoms:**
- 404 errors for API calls
- 500 Internal Server Error
- API documentation not accessible

#### **Diagnosis:**
```bash
# Test API endpoints directly
curl http://localhost:8001/health
curl http://localhost:8001/api/v1/candidates

# Check API service logs
docker-compose logs backend-operate-i

# Check API documentation
open http://localhost:8001/docs
```

#### **Solutions:**

**1. Service Not Running:**
```bash
# Start specific backend service
docker-compose up -d backend-operate-i

# Check service status
docker-compose exec backend-operate-i python -c "import requests; print(requests.get('http://localhost:8001/health').json())"
```

**2. Configuration Issues:**
```bash
# Check environment variables
docker-compose exec backend-operate-i env | grep -E "(DATABASE|REDIS|JWT)"

# Update configuration
docker-compose exec backend-operate-i python -c "
from core.config import settings
print(f'Database: {settings.database_url}')
print(f'Redis: {settings.redis_url}')
"
```

**3. Import/Module Errors:**
```bash
# Check Python path and imports
docker-compose exec backend-operate-i python -c "
import sys
print(sys.path)
from models import candidate
print('Import successful')
"

# Reinstall dependencies if needed
docker-compose exec backend-operate-i pip install -r requirements.txt
```

---

## 🔐 **Authentication Issues**

### **❌ Login Not Working**

#### **Symptoms:**
- "Invalid credentials" for known good passwords
- JWT token errors
- Authentication redirect loops

#### **Diagnosis:**
```bash
# Test authentication endpoint
curl -X POST http://localhost:8001/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@demo.com","password":"admin123"}'

# Check user exists in database
docker-compose exec postgres psql -U talentuser -d talentvelocity \
  -c "SELECT email, is_active FROM users WHERE email='admin@demo.com';"
```

#### **Solutions:**

**1. No Default Users:**
```bash
# Create admin user
docker-compose exec backend-operate-i python scripts/create_admin_user.py

# Or create manually
docker-compose exec backend-operate-i python -c "
from models.user import User
from core.database import SessionLocal
from core.auth import get_password_hash

db = SessionLocal()
user = User(
    email='admin@demo.com',
    hashed_password=get_password_hash('admin123'),
    is_active=True,
    is_superuser=True
)
db.add(user)
db.commit()
print('Admin user created')
"
```

**2. JWT Secret Issues:**
```bash
# Generate new JWT secret
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Update .env file
JWT_SECRET=your_new_secret_here

# Restart services
docker-compose restart backend-operate-i
```

**3. Password Hash Issues:**
```bash
# Reset user password
docker-compose exec backend-operate-i python -c "
from models.user import User
from core.database import SessionLocal
from core.auth import get_password_hash

db = SessionLocal()
user = db.query(User).filter(User.email == 'admin@demo.com').first()
user.hashed_password = get_password_hash('admin123')
db.commit()
print('Password reset')
"
```

---

## 🚀 **Performance Issues**

### **❌ Slow Response Times**

#### **Symptoms:**
- Pages taking >5 seconds to load
- API timeouts
- High CPU/memory usage

#### **Diagnosis:**
```bash
# Check system resources
top
htop
docker stats

# Check database performance
docker-compose exec postgres psql -U talentuser -d talentvelocity -c "
SELECT query, state, query_start 
FROM pg_stat_activity 
WHERE state = 'active' 
ORDER BY query_start;
"

# Check Redis performance
docker-compose exec redis redis-cli info stats
```

#### **Solutions:**

**1. Database Optimization:**
```bash
# Add missing indexes
docker-compose exec postgres psql -U talentuser -d talentvelocity -c "
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_candidates_status ON candidates(status);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_candidates_skills ON candidates USING GIN(skills);
"

# Update table statistics
docker-compose exec postgres psql -U talentuser -d talentvelocity -c "ANALYZE;"
```

**2. Memory Optimization:**
```bash
# Increase container memory limits
# In docker-compose.yml:
services:
  backend-operate-i:
    deploy:
      resources:
        limits:
          memory: 2G
        reservations:
          memory: 1G
```

**3. Enable Caching:**
```bash
# Check Redis connection
docker-compose exec backend-operate-i python -c "
import redis
r = redis.Redis(host='redis', port=6379, db=0)
print(r.ping())
"

# Clear cache if needed
docker-compose exec redis redis-cli FLUSHALL
```

---

## 📧 **Email Issues**

### **❌ Emails Not Sending**

#### **Symptoms:**
- Interview invitations not received
- Password reset emails missing
- No email notifications

#### **Diagnosis:**
```bash
# Check email configuration
docker-compose exec backend-operate-i python -c "
from core.config import settings
print(f'SMTP Host: {settings.smtp_host}')
print(f'SMTP Port: {settings.smtp_port}')
print(f'SMTP User: {settings.smtp_username}')
"

# Test email sending
docker-compose exec backend-operate-i python -c "
from notifications.email_service import send_email
send_email('test@example.com', 'Test Subject', 'Test message')
"
```

#### **Solutions:**

**1. SMTP Configuration:**
```bash
# Update .env with correct SMTP settings
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_TLS=true
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Restart services
docker-compose restart backend-operate-i
```

**2. Gmail App Password:**
```bash
# If using Gmail:
# 1. Enable 2-factor authentication
# 2. Generate app password: https://myaccount.google.com/apppasswords
# 3. Use app password instead of regular password
```

**3. Email Queue Issues:**
```bash
# Check Celery worker status
docker-compose logs celery-worker

# Restart email workers
docker-compose restart celery-worker

# Clear email queue
docker-compose exec redis redis-cli DEL celery
```

---

## 🔧 **Development Issues**

### **❌ Hot Reload Not Working**

#### **Symptoms:**
- Changes not reflected in browser
- Need to restart containers for changes

#### **Solutions:**
```bash
# Ensure volumes are properly mounted
# In docker-compose.yml:
volumes:
  - ./frontend/operate-i:/app:delegated
  - /app/node_modules

# For Windows users, ensure WSL2 is used
# Check Docker Desktop → Settings → General → Use WSL 2 based engine
```

### **❌ Import Errors in Development**

#### **Solutions:**
```bash
# Ensure Python path is correct
export PYTHONPATH="${PYTHONPATH}:/app/backend"

# Or add to .env
PYTHONPATH=/app/backend

# Install in development mode
cd backend
pip install -e .
```

---

## 🐛 **Common Error Messages**

### **Database Errors**

#### **"relation 'candidates' does not exist"**
```bash
# Run database migrations
docker-compose exec backend-operate-i python -m alembic upgrade head
```

#### **"password authentication failed"**
```bash
# Check database credentials in .env
# Reset password if needed
docker-compose exec postgres psql -U postgres -c "ALTER USER talentuser PASSWORD 'newpass';"
```

#### **"too many connections"**
```bash
# Reduce connection pool size in config
DATABASE_POOL_SIZE=5
DATABASE_MAX_OVERFLOW=10

# Or restart PostgreSQL
docker-compose restart postgres
```

### **Redis Errors**

#### **"Connection refused"**
```bash
# Start Redis
docker-compose up -d redis

# Check Redis logs
docker-compose logs redis
```

#### **"MISCONF Redis is configured to save RDB snapshots"**
```bash
# Fix Redis memory issue
docker-compose exec redis redis-cli config set stop-writes-on-bgsave-error no
```

### **Frontend Errors**

#### **"Module not found: Can't resolve"**
```bash
# Clear node_modules and reinstall
cd frontend/operate-i
rm -rf node_modules package-lock.json
npm install
```

#### **"Failed to compile"**
```bash
# Check for syntax errors
npm run lint

# Update dependencies
npm audit fix
```

---

## 📊 **Monitoring & Logs**

### **Log Locations**

#### **Docker Compose:**
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend-operate-i

# With timestamps
docker-compose logs -f -t backend-operate-i
```

#### **Kubernetes:**
```bash
# All pods
kubectl logs -f deployment/backend-operate-i -n talentvelocity

# Previous instance
kubectl logs -f deployment/backend-operate-i --previous -n talentvelocity
```

#### **System Installation:**
```bash
# Application logs
tail -f /var/log/talentvelocity/operate-i.log

# System logs
journalctl -f -u talentvelocity-backend-operate-i

# NGINX logs
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

---

## 🆘 **Getting Additional Help**

### **Before Contacting Support:**

1. **Check this troubleshooting guide**
2. **Review error logs** with timestamps
3. **Try basic fixes** (restart services, clear cache)
4. **Document steps to reproduce** the issue

### **Information to Include:**

```bash
# System information
uname -a
docker --version
docker-compose --version

# Service status
docker-compose ps

# Recent logs
docker-compose logs --tail=100 > logs.txt

# Configuration (remove sensitive data)
cat .env | sed 's/PASSWORD=.*/PASSWORD=***REDACTED***/'
```

### **Support Channels:**

- **Technical Support**: support@talentvelocity.com
- **Community Forum**: https://community.talentvelocity.com
- **GitHub Issues**: https://github.com/talentvelocity/platform/issues
- **Documentation**: https://docs.talentvelocity.com

### **Response Times:**
- **Critical Issues**: 2-4 hours
- **Standard Issues**: 24-48 hours
- **Feature Requests**: 3-5 business days

---

## 🔄 **Emergency Recovery Procedures**

### **Complete System Reset (Development)**
```bash
# WARNING: This deletes all data
docker-compose down -v
docker system prune -f
docker volume prune -f
docker-compose up -d
```

### **Database Recovery**
```bash
# Restore from backup
docker-compose exec postgres psql -U talentuser -d postgres -c "DROP DATABASE IF EXISTS talentvelocity;"
docker-compose exec postgres psql -U talentuser -d postgres -c "CREATE DATABASE talentvelocity;"
gunzip -c backup.sql.gz | docker-compose exec -T postgres psql -U talentuser -d talentvelocity
```

### **Service Restart Sequence**
```bash
# Restart in correct order
docker-compose stop
docker-compose start postgres redis
sleep 10
docker-compose start backend-operate-i backend-admin backend-originate
sleep 5
docker-compose start frontend-operate-i frontend-admin frontend-originate
```

---

**🎯 Still Having Issues?**

If this guide doesn't resolve your problem:

1. **Search our community forum** - others may have faced similar issues
2. **Contact support** with detailed error logs and system information
3. **Schedule a support call** for complex issues (Enterprise customers)

**Remember**: Most issues are common and easily fixable. Don't hesitate to reach out for help!
