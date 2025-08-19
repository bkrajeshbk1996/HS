# 🔌 TalentVelocity API Documentation

Complete API reference for integrating with TalentVelocity Platform.

## 🎯 **Overview**

TalentVelocity provides RESTful APIs for all platform functionality:
- **Authentication & Authorization**
- **Candidate Management** 
- **Job/Demand Management**
- **Interview Scheduling**
- **Reporting & Analytics**
- **User & Role Management**

All APIs follow OpenAPI 3.0 specification and include interactive documentation.

---

## 🔐 **Authentication**

### **JWT Token Authentication**
```bash
# 1. Login to get JWT token
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@company.com",
  "password": "your_password"
}

# Response
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### **Using the Token**
```bash
# Include token in all API requests
curl -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
     https://your-domain.com/api/v1/candidates
```

### **API Keys (Enterprise)**
```bash
# For server-to-server integration
curl -H "X-API-Key: your_api_key" \
     https://your-domain.com/api/v1/candidates
```

---

## 📊 **Service Endpoints**

### **🏢 Operate-I Service (Internal Hiring)**
**Base URL**: `http://localhost:8001` or `https://your-domain.com/api/operate-i`

#### **Candidates**
```bash
# Get all candidates
GET /api/v1/candidates
Parameters: ?limit=20&offset=0&status=active&skills=python,react

# Get candidate by ID
GET /api/v1/candidates/{candidate_id}

# Create new candidate
POST /api/v1/candidates
{
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+1-555-0123",
  "skills": ["Python", "React", "AWS"],
  "experience_years": 5,
  "current_company": "TechCorp",
  "current_role": "Senior Developer"
}

# Update candidate
PUT /api/v1/candidates/{candidate_id}
{
  "status": "in_process",
  "notes": "Great technical interview"
}

# Delete candidate
DELETE /api/v1/candidates/{candidate_id}
```

#### **Demands (Job Openings)**
```bash
# Get all demands
GET /api/v1/demands
Parameters: ?status=open&department=engineering&location=remote

# Create new demand
POST /api/v1/demands
{
  "title": "Senior Software Engineer",
  "description": "Looking for experienced developer...",
  "department": "Engineering",
  "location": "San Francisco, CA",
  "salary_range": {
    "min": 120000,
    "max": 160000,
    "currency": "USD"
  },
  "required_skills": ["Python", "FastAPI", "PostgreSQL"],
  "preferred_skills": ["React", "Docker", "AWS"],
  "urgency": "high"
}

# Update demand
PUT /api/v1/demands/{demand_id}
{
  "status": "filled",
  "filled_by_candidate_id": "candidate_123"
}
```

#### **Interviews**
```bash
# Schedule interview
POST /api/v1/interviews
{
  "candidate_id": "candidate_123",
  "demand_id": "demand_456",
  "interviewer_ids": ["user_789"],
  "scheduled_time": "2024-02-15T14:00:00Z",
  "duration_minutes": 60,
  "interview_type": "technical",
  "meeting_link": "https://zoom.us/j/123456789"
}

# Get interviews
GET /api/v1/interviews
Parameters: ?date=2024-02-15&interviewer_id=user_789&status=scheduled

# Update interview
PUT /api/v1/interviews/{interview_id}
{
  "status": "completed",
  "feedback": "Strong technical skills, good culture fit",
  "recommendation": "hire"
}
```

#### **AI Matching**
```bash
# Get candidate matches for demand
GET /api/v1/matching/demand/{demand_id}/candidates
Parameters: ?limit=10&threshold=0.7

# Response
{
  "matches": [
    {
      "candidate_id": "candidate_123",
      "match_score": 0.92,
      "matching_skills": ["Python", "FastAPI", "PostgreSQL"],
      "missing_skills": ["Docker"],
      "experience_match": 0.95,
      "location_match": 1.0
    }
  ]
}

# Get demand matches for candidate
GET /api/v1/matching/candidate/{candidate_id}/demands
```

---

### **🎯 Originate Service (Demand Management)**
**Base URL**: `http://localhost:8002` or `https://your-domain.com/api/originate`

#### **Service Orders**
```bash
# Create service order
POST /api/v1/service-orders
{
  "title": "Q1 Engineering Hiring Drive",
  "department": "Engineering",
  "requested_roles": [
    {
      "title": "Senior Software Engineer",
      "count": 3,
      "priority": "high"
    },
    {
      "title": "DevOps Engineer", 
      "count": 2,
      "priority": "medium"
    }
  ],
  "budget": 500000,
  "deadline": "2024-03-31",
  "requestor_id": "user_123"
}

# Get service orders
GET /api/v1/service-orders
Parameters: ?status=pending&department=engineering

# Approve service order
PUT /api/v1/service-orders/{order_id}/approve
{
  "approved_budget": 450000,
  "approved_roles": ["all"],
  "approver_notes": "Approved with slight budget adjustment"
}
```

---

### **👤 Profile Manager Service**
**Base URL**: `http://localhost:8003` or `https://your-domain.com/api/profile-manager`

#### **Employee Profiles**
```bash
# Get employee profile
GET /api/v1/profiles/{employee_id}

# Update skills
PUT /api/v1/profiles/{employee_id}/skills
{
  "skills": [
    {
      "name": "Python",
      "level": "expert",
      "years_experience": 5,
      "certified": true
    },
    {
      "name": "React",
      "level": "intermediate",
      "years_experience": 2,
      "certified": false
    }
  ]
}
```

#### **Career Paths**
```bash
# Get career recommendations
GET /api/v1/career-paths/{employee_id}/recommendations

# Response
{
  "recommendations": [
    {
      "target_role": "Senior Software Engineer",
      "match_percentage": 85,
      "required_skills": ["Docker", "Kubernetes"],
      "estimated_timeline": "6-9 months",
      "internal_opportunities": 3
    }
  ]
}
```

---

### **🏢 Admin Service**
**Base URL**: `http://localhost:8005` or `https://your-domain.com/api/admin`

#### **User Management**
```bash
# Create user
POST /api/v1/users
{
  "email": "newuser@company.com",
  "name": "Jane Smith",
  "roles": ["hiring_manager"],
  "department": "Engineering"
}

# Get users
GET /api/v1/users
Parameters: ?role=hr_manager&department=engineering&status=active

# Update user roles
PUT /api/v1/users/{user_id}/roles
{
  "roles": ["hiring_manager", "interviewer"]
}
```

---

## 🔄 **Webhooks**

### **Setting Up Webhooks**
```bash
# Register webhook endpoint
POST /api/v1/webhooks
{
  "url": "https://your-app.com/webhooks/talentvelocity",
  "events": ["candidate.created", "interview.scheduled", "demand.filled"],
  "secret": "your_webhook_secret"
}
```

### **Webhook Events**
```javascript
// Example webhook payload
{
  "event": "candidate.created",
  "timestamp": "2024-02-15T10:30:00Z",
  "data": {
    "candidate_id": "candidate_123",
    "name": "John Doe",
    "email": "john@example.com",
    "source": "linkedin"
  }
}
```

### **Webhook Verification**
```python
import hmac
import hashlib

def verify_webhook(payload, signature, secret):
    expected = hmac.new(
        secret.encode('utf-8'),
        payload,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature)
```

---

## 📊 **Bulk Operations**

### **Bulk Candidate Import**
```bash
POST /api/v1/candidates/bulk
Content-Type: multipart/form-data

# CSV file with columns: name,email,phone,skills,experience_years
# Or JSON array
[
  {
    "name": "John Doe",
    "email": "john@example.com",
    "skills": ["Python", "React"]
  },
  {
    "name": "Jane Smith", 
    "email": "jane@example.com",
    "skills": ["Java", "Spring"]
  }
]
```

### **Bulk Status Updates**
```bash
PUT /api/v1/candidates/bulk-update
{
  "candidate_ids": ["candidate_123", "candidate_456"],
  "updates": {
    "status": "interviewed",
    "stage": "technical_round"
  }
}
```

---

## 📈 **Reporting API**

### **Analytics Endpoints**
```bash
# Hiring metrics
GET /api/v1/reports/metrics
Parameters: ?start_date=2024-01-01&end_date=2024-02-15&department=engineering

# Response
{
  "total_candidates": 150,
  "total_hires": 12,
  "average_time_to_hire_days": 28,
  "cost_per_hire": 4200,
  "conversion_rates": {
    "application_to_interview": 0.25,
    "interview_to_offer": 0.45,
    "offer_to_hire": 0.85
  }
}

# Pipeline report
GET /api/v1/reports/pipeline
{
  "stages": [
    {
      "stage": "applied",
      "count": 145,
      "percentage": 100
    },
    {
      "stage": "screening",
      "count": 67,
      "percentage": 46
    },
    {
      "stage": "interview",
      "count": 34,
      "percentage": 23
    }
  ]
}
```

---

## 🔗 **Integration Examples**

### **Slack Integration**
```python
import requests

# Send hiring update to Slack
def notify_slack_hire(candidate_name, position):
    webhook_url = "https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK"
    message = {
        "text": f"🎉 Great news! We just hired {candidate_name} for {position}!"
    }
    requests.post(webhook_url, json=message)

# Use in webhook handler
def handle_webhook(event_data):
    if event_data['event'] == 'candidate.hired':
        notify_slack_hire(
            event_data['data']['name'],
            event_data['data']['position']
        )
```

### **Email Integration**
```python
# Custom email notifications
def send_interview_reminder(interview_data):
    import smtplib
    from email.mime.text import MIMEText
    
    msg = MIMEText(f"""
    Reminder: You have an interview scheduled
    
    Candidate: {interview_data['candidate_name']}
    Position: {interview_data['position']}
    Time: {interview_data['scheduled_time']}
    Meeting Link: {interview_data['meeting_link']}
    """)
    
    # Send email logic here
```

---

## 📱 **SDKs and Libraries**

### **Python SDK**
```python
from talentvelocity import TalentVelocityClient

client = TalentVelocityClient(
    base_url="https://your-domain.com",
    api_key="your_api_key"
)

# Create candidate
candidate = client.candidates.create({
    "name": "John Doe",
    "email": "john@example.com",
    "skills": ["Python", "React"]
})

# Search candidates
candidates = client.candidates.search(
    skills=["Python"],
    experience_years_min=3
)
```

### **JavaScript/Node.js SDK**
```javascript
import { TalentVelocityClient } from 'talentvelocity-js';

const client = new TalentVelocityClient({
  baseUrl: 'https://your-domain.com',
  apiKey: 'your_api_key'
});

// Create candidate
const candidate = await client.candidates.create({
  name: 'John Doe',
  email: 'john@example.com',
  skills: ['Python', 'React']
});

// Get matching candidates
const matches = await client.matching.getCandidatesForDemand('demand_123');
```

---

## 🔍 **Interactive API Documentation**

### **OpenAPI/Swagger UI**
Once TalentVelocity is running, visit these URLs for interactive API documentation:

- **Operate-I**: http://localhost:8001/docs
- **Originate**: http://localhost:8002/docs  
- **Profile Manager**: http://localhost:8003/docs
- **Admin**: http://localhost:8005/docs

### **Postman Collection**
Import our Postman collection for easy API testing:
```bash
# Download collection
curl -O https://docs.talentvelocity.com/postman/TalentVelocity-API.postman_collection.json

# Import into Postman and set environment variables:
# - base_url: your TalentVelocity instance URL
# - api_key: your API key
```

---

## ⚠️ **Rate Limits and Best Practices**

### **Rate Limits**
- **Standard**: 1000 requests/hour per API key
- **Premium**: 10000 requests/hour per API key
- **Bulk operations**: 100 requests/hour per API key

### **Best Practices**
1. **Cache responses** when possible
2. **Use pagination** for large data sets
3. **Implement exponential backoff** for retries
4. **Validate data** before sending requests
5. **Use webhooks** instead of polling when possible

### **Error Handling**
```python
try:
    response = client.candidates.create(candidate_data)
except TalentVelocityError as e:
    if e.status_code == 429:  # Rate limited
        time.sleep(60)  # Wait and retry
        response = client.candidates.create(candidate_data)
    elif e.status_code == 422:  # Validation error
        print(f"Validation errors: {e.detail}")
    else:
        raise
```

---

## 🛡️ **Security Considerations**

### **API Key Security**
- Never expose API keys in client-side code
- Use environment variables for API keys
- Rotate API keys regularly
- Use different keys for different environments

### **Data Protection**
- All API endpoints use HTTPS in production
- Sensitive data is encrypted at rest
- API access is logged for audit purposes
- GDPR compliance features available

---

## 📞 **API Support**

### **Getting Help**
- **Documentation**: https://docs.talentvelocity.com
- **API Support**: api-support@talentvelocity.com
- **Community Forum**: https://community.talentvelocity.com
- **GitHub Issues**: https://github.com/talentvelocity/api-issues

### **SLA & Support Levels**
- **Community**: Best effort, forum support
- **Professional**: 48-hour response time
- **Enterprise**: 24-hour response time, dedicated support

---

This completes the API documentation. For implementation examples and advanced use cases, see our **Integration Examples** repository and **Developer Tutorials**.
