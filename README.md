# 🚀 TalentVelocity Platform

**The Complete AI-Powered Hiring Platform for Modern Enterprises**

Transform your talent acquisition with intelligent automation, real-time analytics, and seamless workflow management.

## 🎯 Overview
TalentVelocity is a comprehensive, cloud-native hiring platform built with cutting-edge technologies to manage the complete talent acquisition and workforce management lifecycle. From candidate sourcing to onboarding, our platform streamlines every step of your hiring process.

## Architecture

### Technology Stack
- **Frontend**: React.js 18+ with TypeScript, Material-UI
- **Backend**: Python FastAPI with async/await
- **Authentication**: OAuth 2.0 + JWT with Keycloak
- **Databases**: PostgreSQL, MongoDB, Elasticsearch, Redis
- **Message Queue**: RabbitMQ with Celery workers
- **Storage**: S3-compatible object storage
- **Monitoring**: Prometheus + Grafana + ELK Stack
- **Deployment**: Docker + Kubernetes
- **API Gateway**: Kong + NGINX

### Core Modules

1. **Operate-I**: Internal talent matching and interview management
2. **Originate**: Demand creation and service order management
3. **Profile Manager**: Career velocity and skill development
4. **Operate-External**: External candidate management
5. **Admin**: Platform administration and user management

## Features

### 🎯 Core Capabilities
- Advanced talent matching algorithms
- Real-time interview management
- Comprehensive reporting and analytics
- Career path recommendations
- Multi-vendor integration
- Role-based access control

### 🔐 Security & Compliance
- Enterprise SSO integration
- JWT-based authentication
- Role-based authorization
- Audit logging
- Data encryption

### 📊 Monitoring & Alerting
- Real-time system monitoring
- Performance metrics
- Automated alerting
- Log aggregation and analysis

### 📧 Notifications
- Email notifications for reports
- Status update alerts
- System downtime notifications
- Custom notification templates

## Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd HS

# Option A: Run services locally (example)
# Backend (Operate-I)
uvicorn main:app --reload --port 8001 --app-dir backend/operate-i

# Frontend (Operate-I)
cd frontend/operate-i && npm install && npm start

# Option B: Deploy to Cloud Run using the YAMLs in infrastructure/cloudrun/
# (Update image, project and region as needed)
```

### Per-module local run and API docs
- Tip: Python automatically adds `backend/` to sys.path via `sitecustomize.py`, so no PYTHONPATH tweaks are needed.

- Operate-I API
  - Run: `uvicorn main:app --reload --port 8001 --app-dir backend/operate-i`
  - OpenAPI: `http://localhost:8001/docs`
  - Key routers: `/api/v1/demands`, `/api/v1/candidates`, `/api/v1/interviews`, `/api/v1/matching`, `/api/v1/reports`

- Originate API
  - Run: `uvicorn main:app --reload --port 8002 --app-dir backend/originate`
  - OpenAPI: `http://localhost:8002/docs`
  - Key routers: `/api/v1/service-orders`, `/api/v1/approvals`, `/api/v1/reports`, `/api/v1/integrations`

- Profile Manager API
  - Run: `uvicorn main:app --reload --port 8003 --app-dir backend/profile-manager`
  - OpenAPI: `http://localhost:8003/docs`
  - Key routers: `/api/v1/profiles`, `/api/v1/career-paths`, `/api/v1/skills`, `/api/v1/reports`

- Operate-External API
  - Run: `uvicorn main:app --reload --port 8004 --app-dir backend/operate-external`
  - OpenAPI: `http://localhost:8004/docs`
  - Key routers: `/api/v1/candidates`, `/api/v1/interviews`, `/api/v1/allocations`, `/api/v1/reports`

- Admin API
  - Run: `uvicorn main:app --reload --port 8005 --app-dir backend/admin`
  - OpenAPI: `http://localhost:8005/docs`
  - Key routers: `/api/v1/users`, `/api/v1/roles`, `/api/v1/permissions`, `/api/v1/accounts`

- Integration API
  - Run: `uvicorn main:app --reload --port 8006 --app-dir backend/integration`
  - OpenAPI: `http://localhost:8006/docs`
  - Key routers: `/api/v1/ust`, `/api/v1/originate`, `/api/v1/operate-i`, `/api/v1/external`, `/api/v1/health`

## Documentation
- [Complete Architecture Guide](./docs/COMPLETE_ARCHITECTURE_GUIDE.md)
- [Optimized Architecture](./docs/OPTIMIZED_ARCHITECTURE.md)
- [Implementation Summary](./IMPLEMENTATION_SUMMARY.md)
- [Deployment Summary](./DEPLOYMENT_SUMMARY.md)
- API docs: Each service exposes OpenAPI at /docs when running (e.g., http://localhost:8001/docs)

## Testing

Backend tests use pytest and httpx against the ASGI apps without starting lifespans.

```powershell
python -m pip install -r backend/shared/requirements-dev.txt
pytest backend/tests -q
```

What’s covered: smoke checks for each service’s root/health endpoints to validate importability and routing. Extend with domain tests as business logic is added.

## Configuration

- Copy `.env.example` to `.env` as needed per service or use OS env vars. Follow 12‑factor: never commit secrets.
- Dev profile defaults to Postgres + Redis; other datastores are optional and can be disabled by leaving their URLs unset.
