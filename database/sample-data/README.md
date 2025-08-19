# 📊 TalentVelocity Sample Data

This folder contains sample data to help you test and demo the TalentVelocity platform.

## 🎯 **What's Included**

### **Demo Companies:**
- **TechCorp Solutions** - Technology company (2,500 employees)
- **HealthPlus Inc** - Healthcare organization (1,200 employees) 
- **RetailMax** - Retail chain (5,000 employees)

### **Sample Data:**
- **50+ Candidates** with realistic profiles
- **25+ Job Openings** across different departments
- **15+ Interview Records** with feedback
- **10+ Users** with various roles (HR, Manager, Admin)
- **Department Structure** and org charts
- **Skills Database** with 100+ technical and soft skills

## 🚀 **Loading Sample Data**

### **Option 1: Quick Load (Docker)**
```bash
# Load all sample data at once
docker-compose exec backend-operate-i python scripts/load_demo_data.py

# Load specific data sets
docker-compose exec backend-operate-i python scripts/load_demo_data.py --candidates
docker-compose exec backend-operate-i python scripts/load_demo_data.py --demands
docker-compose exec backend-operate-i python scripts/load_demo_data.py --users
```

### **Option 2: SQL Import**
```bash
# Import via SQL
cat sample-data.sql | docker-compose exec -T postgres psql -U talentuser -d talentvelocity

# Or specific tables
psql -U talentuser -d talentvelocity -f candidates.sql
psql -U talentuser -d talentvelocity -f demands.sql
```

### **Option 3: CSV Import (via API)**
```bash
# Import candidates from CSV
curl -X POST http://localhost:8001/api/v1/candidates/bulk \
  -H "Content-Type: multipart/form-data" \
  -F "file=@candidates.csv"

# Import job openings
curl -X POST http://localhost:8001/api/v1/demands/bulk \
  -F "file=@demands.csv"
```

## 👥 **Demo User Accounts**

### **Login Credentials:**
```
Admin User:
  Email: admin@demo.com
  Password: admin123
  Role: System Administrator

HR Manager:
  Email: hr.manager@demo.com  
  Password: hr123
  Role: HR Manager

Hiring Manager - Engineering:
  Email: eng.manager@demo.com
  Password: manager123
  Role: Hiring Manager

Hiring Manager - Sales:
  Email: sales.manager@demo.com
  Password: manager123
  Role: Hiring Manager

Recruiter:
  Email: recruiter@demo.com
  Password: recruiter123
  Role: Recruiter

Interview Coordinator:
  Email: coordinator@demo.com
  Password: coord123
  Role: Interview Coordinator
```

## 📋 **Sample Data Details**

### **Candidates Profile Examples:**
```json
{
  "name": "Sarah Johnson",
  "email": "sarah.johnson@email.com",
  "phone": "+1-555-0123",
  "location": "San Francisco, CA",
  "experience_years": 7,
  "current_company": "TechStartup Inc",
  "current_role": "Senior Software Engineer",
  "skills": ["Python", "React", "AWS", "Docker", "PostgreSQL"],
  "education": [
    {
      "degree": "MS Computer Science",
      "institution": "Stanford University", 
      "graduation_year": 2018
    }
  ],
  "salary_expectations": {
    "min": 140000,
    "max": 170000,
    "currency": "USD"
  },
  "status": "active",
  "source": "LinkedIn",
  "notes": "Strong technical background, excellent communication skills"
}
```

### **Job Opening Examples:**
```json
{
  "title": "Senior Full Stack Developer",
  "department": "Engineering",
  "location": "San Francisco, CA / Remote",
  "employment_type": "Full-time",
  "salary_range": {
    "min": 130000,
    "max": 180000,
    "currency": "USD"
  },
  "required_skills": ["JavaScript", "Python", "React", "Node.js", "PostgreSQL"],
  "preferred_skills": ["AWS", "Docker", "Kubernetes", "GraphQL"],
  "experience_required": "5+ years",
  "education_required": "Bachelor's degree in Computer Science or related field",
  "description": "We're looking for a talented Full Stack Developer to join our growing engineering team...",
  "urgency": "High",
  "status": "Open",
  "hiring_manager": "eng.manager@demo.com"
}
```

### **Interview Sample:**
```json
{
  "candidate_name": "Sarah Johnson",
  "position": "Senior Full Stack Developer", 
  "interview_type": "Technical",
  "scheduled_time": "2024-03-15T14:00:00Z",
  "duration_minutes": 90,
  "interviewer": "John Smith - Engineering Manager",
  "status": "Completed",
  "feedback": "Excellent technical skills, solved coding problems efficiently. Strong system design knowledge. Good cultural fit.",
  "rating": 4.5,
  "recommendation": "Strong Hire",
  "next_steps": "Schedule final interview with VP Engineering"
}
```

## 🏢 **Demo Company Structures**

### **TechCorp Solutions**
```
├── Engineering (150 employees)
│   ├── Frontend Team (45)
│   ├── Backend Team (50) 
│   ├── DevOps Team (25)
│   └── QA Team (30)
├── Sales (80 employees)
│   ├── Inside Sales (40)
│   ├── Field Sales (25)
│   └── Sales Engineering (15)
├── Marketing (40 employees)
├── HR (15 employees)
└── Operations (35 employees)
```

### **Open Positions by Department:**
```
Engineering: 12 open positions
- 3x Senior Software Engineer
- 2x DevOps Engineer  
- 2x Frontend Developer
- 2x Backend Developer
- 1x Engineering Manager
- 1x Principal Architect
- 1x QA Lead

Sales: 8 open positions  
- 4x Account Executive
- 2x Sales Development Rep
- 1x Sales Manager
- 1x Sales Engineer

Marketing: 3 open positions
- 1x Product Marketing Manager
- 1x Content Marketing Specialist
- 1x Digital Marketing Manager

HR: 2 open positions
- 1x Recruiter
- 1x HR Business Partner
```

## 🎭 **Demo Scenarios**

### **Scenario 1: High-Volume Hiring**
- **Company**: RetailMax (5,000 employees)
- **Challenge**: Hire 200 seasonal workers for holiday season
- **Timeline**: 6 weeks
- **Positions**: Store Associates, Cashiers, Warehouse Workers
- **Sample Data**: 500+ candidates, 200+ positions, bulk screening process

### **Scenario 2: Technical Hiring**
- **Company**: TechCorp Solutions  
- **Challenge**: Build engineering team for new product launch
- **Timeline**: 3 months
- **Positions**: Senior Engineers, DevOps, Product Manager
- **Sample Data**: Technical assessments, coding interviews, detailed skill matching

### **Scenario 3: Healthcare Specialized Hiring**
- **Company**: HealthPlus Inc
- **Challenge**: Hire specialized medical professionals
- **Timeline**: Ongoing
- **Positions**: Nurses, Doctors, Medical Technicians
- **Sample Data**: Licensing verification, compliance tracking, credential management

## 📈 **Analytics Sample Data**

### **Hiring Metrics (Last 6 Months):**
```json
{
  "total_applications": 1247,
  "total_hires": 89,
  "average_time_to_hire_days": 28,
  "cost_per_hire": 4200,
  "conversion_rates": {
    "application_to_phone_screen": 0.32,
    "phone_screen_to_interview": 0.45,
    "interview_to_offer": 0.38,
    "offer_to_hire": 0.87
  },
  "source_effectiveness": {
    "LinkedIn": {"applications": 425, "hires": 34, "cost_per_hire": 3800},
    "Indeed": {"applications": 380, "hires": 28, "cost_per_hire": 3200},
    "Referrals": {"applications": 156, "hires": 19, "cost_per_hire": 2100},
    "Company Website": {"applications": 286, "hires": 8, "cost_per_hire": 5200}
  },
  "department_performance": {
    "Engineering": {"avg_time_to_hire": 35, "success_rate": 0.73},
    "Sales": {"avg_time_to_hire": 22, "success_rate": 0.81},
    "Marketing": {"avg_time_to_hire": 26, "success_rate": 0.69}
  }
}
```

## 🔄 **Refreshing Demo Data**

### **Reset to Clean State:**
```bash
# Clear all data and reload fresh samples
docker-compose exec backend-operate-i python scripts/reset_demo_data.py
docker-compose exec backend-operate-i python scripts/load_demo_data.py
```

### **Add More Sample Data:**
```bash
# Generate additional candidates
docker-compose exec backend-operate-i python scripts/generate_candidates.py --count=100

# Generate interview history
docker-compose exec backend-operate-i python scripts/generate_interviews.py --days=30
```

### **Custom Demo Data:**
```bash
# Create custom demo for specific industry
docker-compose exec backend-operate-i python scripts/load_demo_data.py \
  --industry=healthcare \
  --company="Your Company Name" \
  --employees=1000
```

## 🎨 **Customizing Demo Data**

### **Company Branding:**
Edit `demo_config.json`:
```json
{
  "company": {
    "name": "Your Company Name",
    "logo_url": "https://your-domain.com/logo.png", 
    "website": "https://your-domain.com",
    "industry": "Technology",
    "size": "1000-5000"
  },
  "demo_settings": {
    "candidate_count": 100,
    "position_count": 25,
    "interview_count": 50,
    "date_range_days": 90
  }
}
```

### **Industry-Specific Data:**
Available industries:
- `technology` - Software companies, startups
- `healthcare` - Hospitals, clinics, medical device companies  
- `finance` - Banks, fintech, insurance companies
- `retail` - E-commerce, brick-and-mortar stores
- `manufacturing` - Industrial companies, factories
- `consulting` - Professional services firms

## 📞 **Demo Support**

### **Need Help with Demo Data?**
- **Email**: demo-support@talentvelocity.com
- **Documentation**: https://docs.talentvelocity.com/demo-data
- **Video Tutorials**: https://tutorials.talentvelocity.com/demo-setup

### **Custom Demo Creation:**
We can create custom demo data for your specific:
- Industry vertical
- Company size and structure
- Hiring scenarios
- Integration requirements

Contact: custom-demos@talentvelocity.com

---

**🎉 Ready to Explore!**

With this sample data loaded, you can:
- ✅ Test all platform features with realistic data
- ✅ Run hiring workflows from application to hire  
- ✅ Generate reports and analytics
- ✅ Demo to stakeholders with confidence
- ✅ Understand the platform's full capabilities

**Start your demo journey with:** `python scripts/load_demo_data.py`
