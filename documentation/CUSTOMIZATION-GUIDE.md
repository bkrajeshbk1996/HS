# 🎨 TalentVelocity Customization Guide

Learn how to customize TalentVelocity to match your brand, workflows, and business requirements.

## 🎯 **Overview**

TalentVelocity is built for customization with:
- **Configurable UI themes and branding**
- **Flexible workflow configurations**
- **Extensible data models**
- **Plugin architecture for integrations**
- **Multi-language support**

---

## 🏢 **Branding & UI Customization**

### **Logo and Colors**

#### **Frontend Logo Replacement:**
```bash
# Replace logos in each frontend module
frontend/operate-i/src/assets/logo.png          # Main logo (200x50px)
frontend/operate-i/src/assets/logo-dark.png     # Dark theme logo
frontend/operate-i/src/assets/favicon.ico       # Browser icon

# Repeat for all modules:
frontend/admin/src/assets/
frontend/originate/src/assets/
frontend/profile-manager/src/assets/
frontend/operate-external/src/assets/
```

#### **Color Scheme Configuration:**
```javascript
// frontend/shared/theme/colors.js
export const theme = {
  primary: {
    main: '#1976d2',      // Your primary brand color
    light: '#42a5f5',     // Lighter shade
    dark: '#1565c0',      // Darker shade
    contrastText: '#fff'
  },
  secondary: {
    main: '#dc004e',      // Your secondary color
    light: '#ff5983',     // Lighter shade
    dark: '#9a0036',      // Darker shade
    contrastText: '#fff'
  },
  background: {
    default: '#fafafa',   // Page background
    paper: '#fff'         // Component background
  }
}
```

#### **Typography Customization:**
```javascript
// frontend/shared/theme/typography.js
export const typography = {
  fontFamily: [
    'Your-Custom-Font',   // Your brand font
    'Roboto',             // Fallback
    'Arial',
    'sans-serif'
  ].join(','),
  h1: {
    fontSize: '2.5rem',
    fontWeight: 300,
    letterSpacing: '-0.01562em'
  }
}
```

### **Custom CSS Styling**
```css
/* frontend/shared/styles/custom.css */

/* Override default styles */
.MuiAppBar-root {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

/* Custom hiring pipeline colors */
.pipeline-stage-applied { background-color: #e3f2fd; }
.pipeline-stage-screening { background-color: #fff3e0; }
.pipeline-stage-interview { background-color: #f3e5f5; }
.pipeline-stage-offer { background-color: #e8f5e8; }

/* Custom dashboard widgets */
.metric-card {
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}
```

### **Email Template Customization**
```html
<!-- backend/shared/notifications/templates/emails/base.html -->
<!DOCTYPE html>
<html>
<head>
    <style>
        .email-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            text-align: center;
        }
        .company-logo {
            max-height: 60px;
        }
    </style>
</head>
<body>
    <div class="email-header">
        <img src="{{company_logo_url}}" alt="{{company_name}}" class="company-logo">
    </div>
    <div class="email-content">
        {% block content %}{% endblock %}
    </div>
</body>
</html>
```

---

## ⚙️ **Workflow Customization**

### **Hiring Pipeline Stages**
```python
# backend/shared/models/pipeline_config.py
HIRING_STAGES = [
    {
        'id': 'applied',
        'name': 'Application Received',
        'color': '#2196f3',
        'auto_advance': False,
        'required_fields': ['resume'],
        'notifications': ['hiring_manager']
    },
    {
        'id': 'phone_screen',
        'name': 'Phone Screening',
        'color': '#ff9800',
        'auto_advance': False,
        'required_fields': ['phone_screen_notes'],
        'notifications': ['candidate', 'hiring_manager']
    },
    # Add your custom stages here
    {
        'id': 'technical_test',
        'name': 'Technical Assessment',
        'color': '#9c27b0',
        'auto_advance': False,
        'required_fields': ['test_score', 'test_notes'],
        'notifications': ['candidate']
    }
]
```

### **Custom Interview Types**
```python
# backend/operate-i/models/interview.py
INTERVIEW_TYPES = [
    ('phone_screen', 'Phone Screening'),
    ('technical', 'Technical Interview'),
    ('behavioral', 'Behavioral Interview'),
    ('panel', 'Panel Interview'),
    ('culture_fit', 'Culture Fit'),
    # Add your custom types
    ('executive', 'Executive Interview'),
    ('presentation', 'Presentation Interview'),
    ('case_study', 'Case Study Discussion')
]
```

### **Approval Workflows**
```python
# backend/originate/workflows/approval.py
class CustomApprovalWorkflow:
    def __init__(self):
        self.approval_matrix = {
            'budget_under_50k': ['hiring_manager'],
            'budget_50k_100k': ['hiring_manager', 'department_head'],
            'budget_over_100k': ['hiring_manager', 'department_head', 'cfo'],
            'executive_roles': ['hiring_manager', 'department_head', 'ceo']
        }
    
    def get_required_approvers(self, service_order):
        if service_order.total_budget < 50000:
            return self.approval_matrix['budget_under_50k']
        elif service_order.total_budget < 100000:
            return self.approval_matrix['budget_50k_100k']
        else:
            return self.approval_matrix['budget_over_100k']
```

---

## 📊 **Data Model Extensions**

### **Custom Candidate Fields**
```python
# backend/operate-i/models/custom_candidate.py
from sqlalchemy import Column, String, Text, Boolean
from .candidate import Candidate

class CustomCandidateFields(Base):
    __tablename__ = 'custom_candidate_fields'
    
    candidate_id = Column(String, ForeignKey('candidates.id'), primary_key=True)
    
    # Add your custom fields
    security_clearance = Column(String(50))
    willing_to_relocate = Column(Boolean, default=False)
    salary_expectations = Column(Integer)
    notice_period_days = Column(Integer)
    referral_source = Column(String(100))
    linkedin_url = Column(String(255))
    github_url = Column(String(255))
    portfolio_url = Column(String(255))
    additional_notes = Column(Text)
```

### **Custom Job Requirements**
```python
# backend/operate-i/models/custom_demand.py
class CustomDemandFields(Base):
    __tablename__ = 'custom_demand_fields'
    
    demand_id = Column(String, ForeignKey('demands.id'), primary_key=True)
    
    # Add your custom requirements
    security_clearance_required = Column(String(50))
    travel_percentage = Column(Integer)
    remote_work_allowed = Column(Boolean, default=True)
    team_size = Column(Integer)
    reporting_structure = Column(String(100))
    growth_opportunities = Column(Text)
    technology_stack = Column(JSON)  # Store as JSON array
```

### **Frontend Form Extensions**
```typescript
// frontend/operate-i/src/components/CandidateForm.tsx
interface CustomCandidateFields {
  securityClearance?: string;
  willingToRelocate: boolean;
  salaryExpectations?: number;
  noticePeriodDays?: number;
  referralSource?: string;
  linkedinUrl?: string;
  githubUrl?: string;
  portfolioUrl?: string;
}

const CustomFieldsSection = () => (
  <Box>
    <Typography variant="h6">Additional Information</Typography>
    <TextField
      label="Security Clearance"
      name="securityClearance"
      select
      fullWidth
    >
      <MenuItem value="none">None Required</MenuItem>
      <MenuItem value="secret">Secret</MenuItem>
      <MenuItem value="top_secret">Top Secret</MenuItem>
    </TextField>
    
    <FormControlLabel
      control={<Checkbox name="willingToRelocate" />}
      label="Willing to Relocate"
    />
    
    <TextField
      label="Salary Expectations"
      name="salaryExpectations"
      type="number"
      InputProps={{
        startAdornment: <InputAdornment position="start">$</InputAdornment>
      }}
    />
  </Box>
);
```

---

## 🔗 **Custom Integrations**

### **Third-Party ATS Integration**
```python
# backend/integration/connectors/custom_ats.py
class CustomATSConnector:
    def __init__(self, api_key, base_url):
        self.api_key = api_key
        self.base_url = base_url
    
    async def sync_candidates(self):
        """Sync candidates from external ATS"""
        external_candidates = await self.fetch_external_candidates()
        
        for ext_candidate in external_candidates:
            candidate_data = self.transform_candidate_data(ext_candidate)
            await self.create_or_update_candidate(candidate_data)
    
    def transform_candidate_data(self, external_data):
        """Transform external data to TalentVelocity format"""
        return {
            'name': external_data.get('full_name'),
            'email': external_data.get('email_address'),
            'phone': external_data.get('phone_number'),
            'skills': external_data.get('technical_skills', []),
            'external_id': external_data.get('id')
        }
```

### **Slack Integration**
```python
# backend/integration/connectors/slack_integration.py
class SlackIntegration:
    def __init__(self, webhook_url):
        self.webhook_url = webhook_url
    
    async def send_hiring_update(self, event_type, data):
        messages = {
            'candidate_hired': f"🎉 {data['candidate_name']} has been hired for {data['position']}!",
            'interview_scheduled': f"📅 Interview scheduled for {data['candidate_name']} - {data['position']}",
            'offer_extended': f"🤝 Offer extended to {data['candidate_name']} for {data['position']}"
        }
        
        if event_type in messages:
            payload = {'text': messages[event_type]}
            await self.send_webhook(payload)
```

### **Custom Assessment Integration**
```python
# backend/integration/assessments/technical_assessment.py
class TechnicalAssessmentIntegration:
    def __init__(self, provider_config):
        self.provider = provider_config['provider']  # 'codility', 'hackerrank', etc.
        self.api_credentials = provider_config['credentials']
    
    async def create_assessment(self, candidate_id, assessment_config):
        """Create assessment for candidate"""
        assessment_data = {
            'candidate_email': self.get_candidate_email(candidate_id),
            'assessment_template': assessment_config['template'],
            'duration_minutes': assessment_config.get('duration', 90),
            'deadline': assessment_config.get('deadline')
        }
        
        result = await self.provider_api.create_assessment(assessment_data)
        
        # Store assessment reference
        await self.store_assessment_reference(
            candidate_id=candidate_id,
            external_assessment_id=result['id'],
            assessment_url=result['url']
        )
        
        return result
```

---

## 🌐 **Multi-Language Support**

### **Frontend Internationalization**
```javascript
// frontend/shared/i18n/locales/en.json
{
  "common": {
    "save": "Save",
    "cancel": "Cancel",
    "edit": "Edit",
    "delete": "Delete"
  },
  "candidates": {
    "title": "Candidates",
    "create": "Add New Candidate",
    "skills": "Skills",
    "experience": "Experience"
  },
  "hiring": {
    "pipeline": "Hiring Pipeline",
    "interview": "Interview",
    "offer": "Offer"
  }
}
```

```javascript
// frontend/shared/i18n/locales/es.json
{
  "common": {
    "save": "Guardar",
    "cancel": "Cancelar",
    "edit": "Editar",
    "delete": "Eliminar"
  },
  "candidates": {
    "title": "Candidatos",
    "create": "Agregar Nuevo Candidato",
    "skills": "Habilidades",
    "experience": "Experiencia"
  }
}
```

### **Backend Localization**
```python
# backend/shared/i18n/messages.py
MESSAGES = {
    'en': {
        'email_interview_scheduled': 'Your interview has been scheduled',
        'email_offer_extended': 'Congratulations! We would like to offer you the position',
        'notification_new_application': 'New application received'
    },
    'es': {
        'email_interview_scheduled': 'Tu entrevista ha sido programada',
        'email_offer_extended': '¡Felicitaciones! Nos gustaría ofrecerte el puesto',
        'notification_new_application': 'Nueva aplicación recibida'
    }
}
```

---

## 📧 **Custom Notification Templates**

### **Email Templates**
```html
<!-- backend/shared/notifications/templates/emails/custom_interview_scheduled.html -->
{% extends "base.html" %}

{% block content %}
<div style="padding: 20px;">
    <h2>Interview Scheduled - {{company_name}}</h2>
    
    <p>Dear {{candidate_name}},</p>
    
    <p>We're excited to invite you for an interview for the <strong>{{position_title}}</strong> position.</p>
    
    <div style="background: #f5f5f5; padding: 15px; margin: 20px 0; border-radius: 8px;">
        <h3>Interview Details:</h3>
        <ul>
            <li><strong>Date & Time:</strong> {{interview_date}} at {{interview_time}}</li>
            <li><strong>Duration:</strong> {{duration}} minutes</li>
            <li><strong>Type:</strong> {{interview_type}}</li>
            <li><strong>Interviewer(s):</strong> {{interviewer_names}}</li>
            {% if meeting_link %}
            <li><strong>Meeting Link:</strong> <a href="{{meeting_link}}">Join Meeting</a></li>
            {% endif %}
        </ul>
    </div>
    
    <p>Please confirm your attendance by replying to this email.</p>
    
    <p>Best regards,<br>{{company_name}} Hiring Team</p>
</div>
{% endblock %}
```

### **SMS Templates**
```python
# backend/shared/notifications/sms_templates.py
SMS_TEMPLATES = {
    'interview_reminder': """
Hi {{candidate_name}}, reminder: You have an interview tomorrow at {{time}} for {{position}}. 
Meeting link: {{meeting_link}}. Good luck! - {{company_name}}
    """,
    
    'offer_extended': """
Congratulations {{candidate_name}}! We're excited to offer you the {{position}} role at {{company_name}}. 
Check your email for details. - HR Team
    """
}
```

---

## 🔧 **Configuration Files**

### **Application Configuration**
```python
# config/custom_config.py
class CustomConfig:
    # Company branding
    COMPANY_NAME = "Your Company Name"
    COMPANY_LOGO_URL = "https://your-domain.com/logo.png"
    COMPANY_WEBSITE = "https://your-domain.com"
    
    # Hiring pipeline settings
    DEFAULT_PIPELINE_STAGES = [
        'applied', 'phone_screen', 'technical_interview', 
        'final_interview', 'offer', 'hired'
    ]
    
    # Notification settings
    EMAIL_NOTIFICATIONS_ENABLED = True
    SMS_NOTIFICATIONS_ENABLED = False
    SLACK_NOTIFICATIONS_ENABLED = True
    
    # Custom integrations
    ENABLE_CUSTOM_ATS_SYNC = True
    ATS_SYNC_INTERVAL_HOURS = 6
    
    # Assessment integrations
    TECHNICAL_ASSESSMENT_PROVIDER = "codility"
    BACKGROUND_CHECK_PROVIDER = "checkr"
    
    # File upload limits
    MAX_RESUME_SIZE_MB = 10
    ALLOWED_RESUME_FORMATS = ['pdf', 'doc', 'docx']
    
    # Custom fields
    REQUIRED_CANDIDATE_FIELDS = [
        'name', 'email', 'phone', 'resume'
    ]
    OPTIONAL_CANDIDATE_FIELDS = [
        'linkedin_url', 'github_url', 'portfolio_url',
        'salary_expectations', 'notice_period'
    ]
```

### **Environment-Specific Overrides**
```bash
# .env.production
COMPANY_NAME="Acme Corporation"
COMPANY_LOGO_URL="https://acme.com/assets/logo.png"
ENABLE_DEBUG_MODE=false
EMAIL_PROVIDER="sendgrid"
SMS_PROVIDER="twilio"

# Custom database settings
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=30

# Custom integrations
WORKDAY_INTEGRATION_ENABLED=true
WORKDAY_API_URL="https://acme-impl.workday.com"
SLACK_WEBHOOK_URL="https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
```

---

## 🧪 **Testing Your Customizations**

### **Frontend Testing**
```bash
# Test your custom components
cd frontend/operate-i
npm test -- --testPathPattern=CustomComponents

# Test custom themes
npm run test:theme

# Build and verify
npm run build
npm run preview
```

### **Backend Testing**
```bash
# Test custom models
cd backend
python -m pytest tests/test_custom_models.py

# Test custom integrations
python -m pytest tests/test_custom_integrations.py

# Test custom workflows
python -m pytest tests/test_custom_workflows.py
```

### **End-to-End Testing**
```bash
# Test complete custom workflows
npm run test:e2e -- --spec="custom-hiring-workflow.spec.js"
```

---

## 🔄 **Deployment & Updates**

### **Custom Build Process**
```bash
# Build with custom configurations
./scripts/build-custom.sh production

# Deploy with custom settings
./scripts/deploy-custom.sh --environment=production --config=acme
```

### **Maintaining Customizations**
```bash
# Create custom branch for your modifications
git checkout -b custom/acme-corp
git commit -am "Add Acme Corp customizations"

# When updating TalentVelocity
git fetch origin
git rebase origin/main

# Resolve any conflicts and test
npm run test:all
```

---

## 📚 **Best Practices**

### **Customization Guidelines**
1. **Keep customizations modular** - Use plugins and extensions
2. **Document your changes** - Maintain clear documentation
3. **Test thoroughly** - Custom code should be well-tested
4. **Version control** - Use separate branches for customizations
5. **Performance monitoring** - Ensure customizations don't impact performance

### **Common Pitfalls to Avoid**
- Modifying core files directly (use extensions instead)
- Hardcoding values (use configuration files)
- Ignoring database migrations for custom fields
- Not testing integrations thoroughly
- Forgetting to update documentation

---

## 🆘 **Getting Help**

### **Customization Support**
- **Email**: customization@talentvelocity.com
- **Documentation**: https://docs.talentvelocity.com/customization
- **Examples Repository**: https://github.com/talentvelocity/customization-examples
- **Community Forum**: https://community.talentvelocity.com/customization

### **Professional Services**
For complex customizations, consider our professional services:
- **Custom Development**: $150-200/hour
- **Integration Services**: $5,000-15,000 per integration
- **Training & Consulting**: $200/hour
- **Dedicated Support**: $500/month per project

Contact: professional-services@talentvelocity.com

---

**Happy Customizing!** 🎨 Make TalentVelocity truly yours with these customization options.
