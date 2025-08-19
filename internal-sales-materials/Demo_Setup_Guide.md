# Demo Setup Guide & Presentation Materials
## TalentVelocity Platform

### 🎯 Demo Environment Overview

This guide helps you set up compelling demos that showcase the platform's key features and value propositions to prospects.

---

## **📋 Demo Preparation Checklist**

### **Pre-Demo Setup (24 hours before):**
- [ ] Deploy demo environment with sample data
- [ ] Test all demo scenarios and user flows
- [ ] Customize branding for prospect (logo, colors)
- [ ] Prepare prospect-specific talking points
- [ ] Set up screen sharing and presentation tools
- [ ] Create backup demo recordings (just in case)

### **Demo Day Preparation:**
- [ ] Test internet connection and backup options
- [ ] Prepare demo environment with fresh data
- [ ] Have customer reference contacts ready
- [ ] Print/prepare follow-up materials
- [ ] Set up recording for internal review

---

## **🚀 Quick Demo Environment Setup**

### **Option 1: Docker Compose (Recommended for Demos)**

```bash
# Create demo environment setup script
cat > setup-demo.sh << 'EOF'
#!/bin/bash

echo "🚀 Setting up TalentVelocity Platform Demo Environment..."

# Clone repository
git clone https://github.com/your-org/ust-hiring-platform.git demo-env
cd demo-env

# Copy demo configuration
cp config/demo.env .env

# Start services with demo data
docker-compose -f docker-compose.demo.yml up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 30

# Load sample data
docker-compose exec backend python scripts/load_demo_data.py

# Verify setup
echo "✅ Demo environment ready!"
echo "Frontend: http://localhost:3000"
echo "Admin Panel: http://localhost:3000/admin"
echo "API Docs: http://localhost:8001/docs"

echo "Demo Users:"
echo "- Admin: admin@ustdemo.com / demo123"
echo "- HR Manager: hr@ustdemo.com / demo123"
echo "- Hiring Manager: manager@ustdemo.com / demo123"
echo "- Candidate: candidate@ustdemo.com / demo123"

EOF

chmod +x setup-demo.sh
./setup-demo.sh
```

### **Option 2: Cloud-Based Demo (AWS/GCP)**

```bash
# Cloud demo deployment script
cat > deploy-cloud-demo.sh << 'EOF'
#!/bin/bash

# Set demo environment variables
export DEMO_ENVIRONMENT="prospect-demo-$(date +%Y%m%d)"
export CLOUD_PROVIDER="aws"  # or "gcp"
export DEMO_REGION="us-east-1"

echo "🌟 Deploying cloud demo environment: $DEMO_ENVIRONMENT"

# Deploy infrastructure
kubectl apply -f infrastructure/demo/k8s-manifests/
kubectl apply -f infrastructure/demo/demo-data-configmap.yaml

# Wait for deployment
kubectl rollout status deployment/frontend
kubectl rollout status deployment/backend

# Get demo URLs
export DEMO_URL=$(kubectl get service frontend-service -o jsonpath='{.status.loadBalancer.ingress[0].hostname}')
echo "✅ Demo available at: https://$DEMO_URL"

EOF

chmod +x deploy-cloud-demo.sh
```

---

## **📊 Sample Demo Data Sets**

### **Demo Company Profile: "TechCorp Solutions"**

```yaml
# demo-company-config.yaml
company:
  name: "TechCorp Solutions"
  industry: "Technology Services"
  size: 2500
  locations: ["New York", "San Francisco", "Austin"]
  hiring_volume: 200  # annual hires

departments:
  - name: "Engineering"
    size: 800
    open_positions: 45
  - name: "Sales"
    size: 400
    open_positions: 25
  - name: "Marketing"
    size: 150
    open_positions: 12
  - name: "Operations"
    size: 300
    open_positions: 18

demo_users:
  admin:
    email: "admin@techcorp-demo.com"
    name: "Sarah Chen"
    role: "Platform Administrator"
    
  hr_director:
    email: "hr@techcorp-demo.com"
    name: "Michael Rodriguez"
    role: "HR Director"
    
  hiring_managers:
    - email: "eng-manager@techcorp-demo.com"
      name: "David Kim"
      role: "Engineering Manager"
      department: "Engineering"
      
    - email: "sales-manager@techcorp-demo.com"
      name: "Lisa Thompson"
      role: "Sales Director"
      department: "Sales"
```

### **Sample Job Positions for Demo:**

```python
# demo_positions.py
demo_positions = [
    {
        "title": "Senior Software Engineer",
        "department": "Engineering",
        "location": "San Francisco",
        "type": "Full-time",
        "salary_range": "$120,000 - $160,000",
        "status": "Active",
        "applications": 67,
        "in_process": 12,
        "skills": ["Python", "React", "AWS", "Kubernetes"],
        "posted_date": "2024-01-15",
        "priority": "High"
    },
    {
        "title": "Product Marketing Manager",
        "department": "Marketing", 
        "location": "New York",
        "type": "Full-time",
        "salary_range": "$90,000 - $120,000",
        "status": "Active",
        "applications": 43,
        "in_process": 8,
        "skills": ["Product Marketing", "Content Strategy", "Analytics"],
        "posted_date": "2024-01-10",
        "priority": "Medium"
    },
    {
        "title": "Enterprise Sales Rep",
        "department": "Sales",
        "location": "Austin",
        "type": "Full-time", 
        "salary_range": "$80,000 - $110,000",
        "status": "Active",
        "applications": 89,
        "in_process": 15,
        "skills": ["B2B Sales", "CRM", "Enterprise Software"],
        "posted_date": "2024-01-08",
        "priority": "High"
    }
]
```

### **Sample Candidate Profiles:**

```python
# demo_candidates.py
demo_candidates = [
    {
        "name": "Alex Johnson",
        "email": "alex.johnson@email.com",
        "phone": "+1-555-0101",
        "location": "San Francisco, CA",
        "experience": "5 years",
        "skills": ["Python", "Django", "React", "PostgreSQL", "AWS"],
        "current_company": "StartupXYZ",
        "current_role": "Full Stack Developer",
        "education": "BS Computer Science - Stanford",
        "status": "Interview Scheduled",
        "applied_for": "Senior Software Engineer",
        "match_score": 92,
        "interview_notes": "Strong technical background, great cultural fit",
        "availability": "2 weeks notice"
    },
    {
        "name": "Maria Santos", 
        "email": "maria.santos@email.com",
        "phone": "+1-555-0102",
        "location": "New York, NY",
        "experience": "7 years",
        "skills": ["Product Marketing", "Go-to-Market", "Content Strategy", "Analytics"],
        "current_company": "MarketingCorp",
        "current_role": "Senior Marketing Manager",
        "education": "MBA Marketing - Columbia",
        "status": "Offer Extended",
        "applied_for": "Product Marketing Manager",
        "match_score": 88,
        "interview_notes": "Excellent strategic thinking, proven track record",
        "availability": "3 weeks notice"
    }
]
```

---

## **🎭 Demo Flow Script (20-minute presentation)**

### **Opening (2 minutes)**
```
"Good [morning/afternoon], [Prospect Name]. Thank you for taking the time to see 
how TalentVelocity can transform your hiring process.

I understand that [specific pain point mentioned in discovery call], and today 
I'll show you exactly how our platform addresses that challenge.

This is TechCorp Solutions, a company similar to yours in size and hiring 
complexity. Let me walk you through a typical day in their hiring workflow."
```

### **Scene 1: HR Director Dashboard (3 minutes)**
```
[Login as Michael Rodriguez - HR Director]

"Let's start where Michael, the HR Director, begins his day - the executive 
dashboard.

[Point to metrics on screen]
- Notice the real-time pipeline: 142 active applications across 20 open positions
- Time-to-hire average: 24 days (down from 45 days before TalentVelocity)
- This red alert shows a bottleneck in Engineering interviews

[Click on Engineering alert]
- The system identified that Engineering interviews are backing up
- It's automatically suggesting we add 2 more interviewers to the rotation
- Michael can implement this with one click

This is the kind of predictive intelligence that keeps your pipeline flowing."
```

### **Scene 2: AI-Powered Matching (4 minutes)**
```
[Switch to Engineering Manager view - David Kim]

"Now let's see how David, an Engineering Manager, finds the perfect candidate.

[Navigate to Senior Software Engineer position]
- 67 applications for this role
- Instead of reviewing all manually, watch this...

[Click 'AI Matching' button]
- The AI analyzes job requirements against candidate profiles
- Skills matching, experience weighting, location preferences
- Cultural fit scoring based on previous successful hires

[Show top matches]
- Alex Johnson: 92% match score
- The system highlighted why: 5 years experience, perfect skill alignment
- Previous candidates with similar profiles had 87% success rate

[Click on Alex's profile]
- Complete 360-degree view: skills, experience, interview history
- Even shows his GitHub contributions and project portfolio
- David can make informed decisions in seconds, not hours."
```

### **Scene 3: Interview Management (3 minutes)**
```
[Show interview scheduling interface]

"Let's schedule Alex for interviews.

[Click 'Schedule Interview']
- System checks everyone's calendars automatically
- Suggests optimal interview panel based on role requirements  
- Sends calendar invites and prep materials instantly

[Show interview dashboard]
- Real-time interview progress tracking
- Interviewer feedback forms integrated
- Automated follow-up reminders

[Show mobile view]
- Hiring managers can review candidates and provide feedback from anywhere
- All data syncs in real-time

This eliminates the back-and-forth emails that slow down your hiring process."
```

### **Scene 4: Internal Mobility Integration (3 minutes)**
```
[Switch to internal employee view]

"Here's something unique about TalentVelocity - internal mobility integration.

[Show internal talent pool]
- Sarah Chen from Marketing has been developing Python skills
- The system identified she could be a fit for a Technical Product Manager role
- It's recommending a career transition path

[Show career development plan]
- Skills gap analysis: what Sarah needs to develop
- Internal training recommendations
- Timeline for role transition
- Manager approval workflow

This means you're not just hiring externally - you're developing and retaining 
your existing talent. Companies see 40% better retention when employees 
see clear career paths."
```

### **Scene 5: Analytics & ROI (3 minutes)**
```
[Navigate to analytics dashboard]

"Finally, let's look at the data that drives decisions.

[Show hiring metrics]
- Source effectiveness: LinkedIn vs Indeed vs referrals
- Cost per hire by department: Engineering $4,200, Sales $2,800
- Time-to-hire trends: 20% improvement quarter-over-quarter

[Show predictive analytics]
- Seasonal hiring patterns
- Department growth projections
- Budget impact forecasting

[Point to ROI calculator]
- Total platform impact: $1.2M saved annually
- Faster hires = earlier productivity = revenue impact
- Better matches = lower turnover = cost savings

This data helps you justify hiring investments and optimize your strategies."
```

### **Closing (2 minutes)**
```
"So in summary, TalentVelocity gives you:

1. Real-time intelligence that prevents bottlenecks
2. AI-powered matching that improves hire quality by 40%
3. Integrated workflows that reduce administrative burden  
4. Internal mobility that increases retention by 35%
5. Analytics that prove ROI and guide strategy

The best part? This entire demo environment was set up in 2 hours. Compare 
that to the 6-12 months needed for Workday or Oracle.

I have two questions for you:
1. Which of these capabilities would have the biggest impact on your hiring?
2. What would it mean for your organization to cut time-to-hire in half?"

[Listen to responses, then transition to next steps]
```

---

## **🛠️ Demo Environment Management**

### **Demo Reset Script:**
```bash
#!/bin/bash
# reset-demo.sh - Clean slate for each demo

echo "🔄 Resetting demo environment..."

# Reset database to clean state
docker-compose exec backend python scripts/reset_demo_data.py

# Clear temporary files and logs
docker-compose exec backend rm -rf /tmp/demo-files/*
docker-compose exec frontend npm run clear-cache

# Restart services for fresh session
docker-compose restart

echo "✅ Demo environment reset complete!"
```

### **Custom Branding Script:**
```bash
#!/bin/bash
# customize-branding.sh - Adapt demo for specific prospect

PROSPECT_NAME=$1
PROSPECT_LOGO_URL=$2

echo "🎨 Customizing demo for $PROSPECT_NAME..."

# Update company name in demo data
sed -i "s/TechCorp Solutions/$PROSPECT_NAME Demo/g" config/demo-data.sql

# Download and set custom logo
curl -o frontend/src/assets/demo-logo.png "$PROSPECT_LOGO_URL"

# Restart frontend to reflect changes
docker-compose restart frontend

echo "✅ Demo customized for $PROSPECT_NAME!"
```

---

## **📞 Demo Best Practices**

### **🎯 Pre-Demo Preparation:**
- **Research the prospect**: Industry, size, current tools, pain points
- **Customize the narrative**: Use their industry terminology and examples
- **Prepare for questions**: Have technical documentation and pricing ready
- **Test everything**: Run through the entire demo flow beforehand

### **🎯 During the Demo:**
- **Keep it interactive**: Ask questions, get their input
- **Focus on value**: Connect every feature to business impact
- **Handle objections**: Address concerns immediately and honestly
- **Stay on time**: Respect their schedule, offer deep-dive sessions separately

### **🎯 Post-Demo Follow-up:**
- **Send recap email** within 2 hours with key points discussed
- **Provide trial access** to the demo environment for their team
- **Share relevant case studies** from similar companies
- **Schedule technical deep-dive** with their IT team if interested

---

## **🎥 Demo Recording & Training Materials**

### **Demo Video Scripts:**
```
# 5-minute overview video script
"TalentVelocity Platform - 5 Minute Overview"

0:00-0:30 - Problem statement and hook
0:30-1:30 - Platform overview and architecture
1:30-3:00 - Key features demonstration
3:00-4:30 - Business impact and ROI
4:30-5:00 - Call to action and next steps
```

### **Training Materials for Sales Team:**
- **Platform deep-dive training** (2-hour session)
- **Demo script variations** for different industries
- **Objection handling guide** with responses
- **Technical FAQ** for common questions
- **Pricing and negotiation guidelines**

---

## **📊 Demo Success Metrics**

### **Track These KPIs:**
- **Demo-to-trial conversion**: Target >60%
- **Trial-to-purchase conversion**: Target >25%
- **Average deal size**: Track by prospect size/industry
- **Time from demo to close**: Target <30 days
- **Customer satisfaction**: Post-demo feedback scores

### **Demo Feedback Collection:**
```
Post-Demo Survey:
1. How well did the demo address your hiring challenges? (1-5)
2. Which features were most valuable to your organization?
3. What concerns do you have about implementation?
4. What's your timeline for making a decision?
5. Who else should be involved in the evaluation process?
```

---

## **🚀 Advanced Demo Scenarios**

### **Enterprise Compliance Demo:**
- Show GDPR data handling and privacy controls
- Demonstrate audit logging and reporting
- Display security features and access controls

### **Technical Integration Demo:**
- Live API demonstration with Postman
- Show webhook integrations with Slack/Teams
- Demonstrate SSO setup and user provisioning

### **High-Volume Hiring Demo:**
- Bulk candidate upload and processing
- Mass interview scheduling
- Automated screening and filtering workflows

---

## **📝 Demo Environment Troubleshooting**

### **Common Issues & Solutions:**

**Issue**: Demo environment slow or unresponsive
```bash
# Solution: Restart with resource cleanup
docker-compose down
docker system prune -f
docker-compose up -d
```

**Issue**: Sample data not loading correctly
```bash
# Solution: Reset and reload demo data
docker-compose exec backend python scripts/reset_demo_data.py
docker-compose exec backend python scripts/load_demo_data.py
```

**Issue**: Authentication not working
```bash
# Solution: Reset demo users and sessions
docker-compose exec backend python scripts/reset_demo_users.py
```

### **Demo Environment Monitoring:**
```bash
# Check service health
docker-compose ps
curl http://localhost:8001/health
curl http://localhost:3000/health

# Monitor resource usage
docker stats
```

This comprehensive demo setup ensures you can deliver compelling, professional demonstrations that effectively showcase the platform's value and drive sales conversations forward.
