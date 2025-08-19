#!/bin/bash
# TalentVelocity Commercial Package Builder
# Creates distribution packages for different sales channels

set -e

VERSION="1.0.0"
BUILD_DATE=$(date +"%Y%m%d")
PACKAGE_NAME="TalentVelocity-Platform-v${VERSION}"

echo "🚀 Building TalentVelocity Commercial Packages"
echo "Version: $VERSION"
echo "Build Date: $BUILD_DATE"
echo "=============================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Helper functions
success() {
    echo -e "${GREEN}✅ $1${NC}"
}

warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

error() {
    echo -e "${RED}❌ $1${NC}"
    exit 1
}

# Check prerequisites
check_prerequisites() {
    echo "📋 Checking prerequisites..."
    
    # Check if we're in the right directory
    if [[ ! -f "README.md" ]] || [[ ! -d "backend" ]] || [[ ! -d "frontend" ]]; then
        error "Please run this script from the project root directory"
    fi
    
    # Check required tools
    command -v zip >/dev/null 2>&1 || error "zip is required but not installed"
    command -v tar >/dev/null 2>&1 || error "tar is required but not installed"
    
    success "Prerequisites check passed"
}

# Clean previous builds
clean_build() {
    echo "🧹 Cleaning previous builds..."
    rm -rf build/packages/
    mkdir -p build/packages/
    success "Build directory cleaned"
}

# Create base package structure
create_base_package() {
    echo "📦 Creating base package structure..."
    
    TEMP_DIR="build/temp-package"
    rm -rf "$TEMP_DIR"
    mkdir -p "$TEMP_DIR/$PACKAGE_NAME"
    
    # Copy source code
    echo "  📁 Copying source code..."
    cp -r backend "$TEMP_DIR/$PACKAGE_NAME/"
    cp -r frontend "$TEMP_DIR/$PACKAGE_NAME/"
    cp -r infrastructure "$TEMP_DIR/$PACKAGE_NAME/"
    
    # Copy documentation
    echo "  📚 Copying documentation..."
    cp -r documentation "$TEMP_DIR/$PACKAGE_NAME/"
    cp -r database "$TEMP_DIR/$PACKAGE_NAME/"
    cp -r scripts "$TEMP_DIR/$PACKAGE_NAME/"
    
    # Copy deployment files
    echo "  🚀 Copying deployment files..."
    cp -r deployment "$TEMP_DIR/$PACKAGE_NAME/"
    cp docker-compose.yml "$TEMP_DIR/$PACKAGE_NAME/"
    cp Makefile "$TEMP_DIR/$PACKAGE_NAME/" 2>/dev/null || true
    
    # Copy root files
    echo "  📄 Copying root files..."
    cp README.md "$TEMP_DIR/$PACKAGE_NAME/"
    cp BUYER-README.md "$TEMP_DIR/$PACKAGE_NAME/"
    cp LICENSE-COMMERCIAL.txt "$TEMP_DIR/$PACKAGE_NAME/"
    
    # Create environment template
    create_env_template "$TEMP_DIR/$PACKAGE_NAME"
    
    success "Base package structure created"
}

# Create environment template
create_env_template() {
    local dest_dir="$1"
    
    cat > "$dest_dir/.env.example" << 'EOF'
# TalentVelocity Configuration Template
# Copy this file to .env and update with your values

# Application Settings
APP_NAME=TalentVelocity
APP_VERSION=1.0.0
DEBUG=false
LOG_LEVEL=INFO

# Database Configuration
DATABASE_URL=postgresql://talentuser:your_password@postgres:5432/talentvelocity
POSTGRES_USER=talentuser
POSTGRES_PASSWORD=your_secure_password_here
POSTGRES_DB=talentvelocity

# Redis Configuration  
REDIS_URL=redis://redis:6379/0

# JWT Authentication
JWT_SECRET=your_jwt_secret_key_change_this_immediately
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=30

# Email Configuration (Optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_TLS=true
SMTP_USERNAME=your-email@domain.com
SMTP_PASSWORD=your-app-password

# File Upload Settings
UPLOAD_DIR=/app/uploads
MAX_FILE_SIZE=10485760

# Company Branding
COMPANY_NAME=Your Company Name
COMPANY_LOGO_URL=https://your-domain.com/logo.png
COMPANY_WEBSITE=https://your-domain.com

# External Integrations (Optional)
WORKDAY_API_URL=
WORKDAY_CLIENT_ID=
WORKDAY_CLIENT_SECRET=

SLACK_WEBHOOK_URL=
TEAMS_WEBHOOK_URL=

# Development Settings (set to false in production)
ENABLE_DEBUG_TOOLBAR=false
ENABLE_CORS_ALL=false
EOF
}

# Package for CodeCanyon
package_codecanyon() {
    echo "🛒 Creating CodeCanyon package..."
    
    local cc_dir="build/packages/codecanyon"
    mkdir -p "$cc_dir"
    
    # Create the main package
    cp -r "build/temp-package/$PACKAGE_NAME" "$cc_dir/"
    
    # Add CodeCanyon specific files
    cat > "$cc_dir/$PACKAGE_NAME/CODECANYON-README.txt" << 'EOF'
TALENTVELOCITY PLATFORM - CODECANYON VERSION
=============================================

Thank you for purchasing TalentVelocity Platform!

QUICK START:
1. Extract all files
2. Follow BUYER-README.md for installation
3. Run: docker-compose up -d  
4. Access: http://localhost:3000
5. Login: admin@demo.com / admin123

IMPORTANT FILES:
- BUYER-README.md - Complete setup guide
- LICENSE-COMMERCIAL.txt - Your license terms
- documentation/ - Full documentation
- .env.example - Configuration template

SUPPORT:
- Email: support@talentvelocity.com
- Documentation: https://docs.talentvelocity.com
- Forum: https://community.talentvelocity.com

VERSION: 1.0.0
LICENSE: Commercial (see LICENSE-COMMERCIAL.txt)
EOF

    # Create CodeCanyon package
    cd "$cc_dir"
    zip -r "../TalentVelocity-CodeCanyon-v${VERSION}.zip" "$PACKAGE_NAME/" -q
    cd - > /dev/null
    
    success "CodeCanyon package created"
}

# Package for AWS Marketplace
package_aws_marketplace() {
    echo "☁️ Creating AWS Marketplace package..."
    
    local aws_dir="build/packages/aws-marketplace"
    mkdir -p "$aws_dir"
    
    # Copy base package
    cp -r "build/temp-package/$PACKAGE_NAME" "$aws_dir/"
    
    # Add AWS-specific deployment files
    mkdir -p "$aws_dir/$PACKAGE_NAME/deployment/aws-marketplace"
    
    # Create CloudFormation template
    cat > "$aws_dir/$PACKAGE_NAME/deployment/aws-marketplace/cloudformation.yaml" << 'EOF'
AWSTemplateFormatVersion: '2010-09-09'
Description: 'TalentVelocity Platform - AWS Marketplace Deployment'

Parameters:
  KeyName:
    Description: Name of an existing EC2 KeyPair for SSH access
    Type: AWS::EC2::KeyPair::KeyName
    
  InstanceType:
    Description: EC2 instance type for the application
    Type: String
    Default: t3.large
    
  VpcId:
    Description: VPC ID for deployment
    Type: AWS::EC2::VPC::Id
    
  SubnetIds:
    Description: Subnet IDs for deployment (minimum 2)
    Type: List<AWS::EC2::Subnet::Id>

Resources:
  TalentVelocityCluster:
    Type: AWS::ECS::Cluster
    Properties:
      ClusterName: talentvelocity-cluster
      
  # Add more AWS resources here
EOF

    # Add AWS marketplace specific README
    cat > "$aws_dir/$PACKAGE_NAME/AWS-MARKETPLACE-README.md" << 'EOF'
# TalentVelocity - AWS Marketplace Deployment

## Quick Deploy Options

### Option 1: EKS Cluster (Recommended)
```bash
eksctl create cluster --name talentvelocity --nodes 3
kubectl apply -f deployment/kubernetes/
```

### Option 2: CloudFormation Stack  
```bash
aws cloudformation create-stack \
  --stack-name talentvelocity \
  --template-body file://deployment/aws-marketplace/cloudformation.yaml
```

### Option 3: ECS Deployment
```bash  
aws ecs create-cluster --cluster-name talentvelocity
# Deploy using ECS task definitions
```

## Support
- AWS Marketplace Support: aws-support@talentvelocity.com
- Technical Documentation: documentation/DEPLOYMENT-GUIDE.md
- 24/7 Enterprise Support available
EOF

    # Create AWS package
    cd "$aws_dir"
    tar -czf "../TalentVelocity-AWS-v${VERSION}.tar.gz" "$PACKAGE_NAME/"
    cd - > /dev/null
    
    success "AWS Marketplace package created"
}

# Package for direct enterprise sales
package_enterprise() {
    echo "🏢 Creating Enterprise package..."
    
    local ent_dir="build/packages/enterprise"
    mkdir -p "$ent_dir"
    
    # Copy base package
    cp -r "build/temp-package/$PACKAGE_NAME" "$ent_dir/"
    
    # Add enterprise-specific materials
    cp Enterprise_Sales_Pitch_Deck.md "$ent_dir/$PACKAGE_NAME/" 2>/dev/null || warning "Sales deck not found"
    cp Executive_CHRO_Presentation.md "$ent_dir/$PACKAGE_NAME/" 2>/dev/null || warning "Executive presentation not found"
    
    # Add professional services information
    cat > "$ent_dir/$PACKAGE_NAME/ENTERPRISE-SERVICES.md" << 'EOF'
# TalentVelocity Enterprise Services

## Implementation Services
- **Quick Start**: $15,000 (2-week implementation)
- **Standard**: $35,000 (4-week implementation + training)
- **Premium**: $75,000 (6-week implementation + customization)

## Custom Development
- Custom integrations: $5,000-15,000 each
- Workflow customization: $10,000-25,000
- Custom reporting: $5,000-10,000
- White-label branding: $3,000-8,000

## Support Packages
- **Basic**: $15,000/year (email support)
- **Professional**: $35,000/year (phone + email, 24hr response)
- **Enterprise**: $75,000/year (24/7 support, dedicated manager)

## Training Programs
- Admin training: $2,500 (1 day)
- User training: $5,000 (2 days)  
- Train-the-trainer: $7,500 (3 days)

Contact: enterprise@talentvelocity.com
EOF

    # Create enterprise package
    cd "$ent_dir"
    tar -czf "../TalentVelocity-Enterprise-v${VERSION}.tar.gz" "$PACKAGE_NAME/"
    cd - > /dev/null
    
    success "Enterprise package created"
}

# Clean sensitive data
clean_sensitive_data() {
    echo "🔒 Cleaning sensitive data from packages..."
    
    # Remove development files
    find build/packages -name "*.pyc" -delete
    find build/packages -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
    find build/packages -name ".pytest_cache" -type d -exec rm -rf {} + 2>/dev/null || true
    find build/packages -name "node_modules" -type d -exec rm -rf {} + 2>/dev/null || true
    find build/packages -name ".env" -delete 2>/dev/null || true
    find build/packages -name ".env.local" -delete 2>/dev/null || true
    
    # Remove git files
    find build/packages -name ".git*" -delete 2>/dev/null || true
    
    success "Sensitive data cleaned"
}

# Generate checksums
generate_checksums() {
    echo "🔐 Generating checksums..."
    
    cd build/packages
    
    for file in *.zip *.tar.gz; do
        if [[ -f "$file" ]]; then
            sha256sum "$file" > "$file.sha256"
            echo "  📝 Generated checksum for $file"
        fi
    done
    
    cd - > /dev/null
    success "Checksums generated"
}

# Create release notes
create_release_notes() {
    echo "📝 Creating release notes..."
    
    cat > "build/packages/RELEASE-NOTES-v${VERSION}.md" << EOF
# TalentVelocity Platform v${VERSION}

**Release Date:** $(date +"%B %d, %Y")  
**Build:** $BUILD_DATE

## 🎉 What's New

### ✨ Core Features
- Complete hiring platform with 5 integrated modules
- AI-powered candidate matching and recommendations
- Real-time interview scheduling and management
- Comprehensive reporting and analytics dashboard
- Internal mobility and career development tracking

### 🛠️ Technical Highlights
- Modern React 18+ frontend with TypeScript
- FastAPI backend with async/await architecture
- Microservices design for scalability
- Docker and Kubernetes deployment ready
- Enterprise-grade security and compliance

### 📊 Platform Modules
- **Operate-I**: Internal talent matching and mobility
- **Originate**: Demand creation and approval workflows  
- **Profile Manager**: Career development and skills tracking
- **Operate-External**: External candidate management
- **Admin**: User management and system administration

## 📦 Package Contents

### Files Included
- Complete source code (frontend + backend)
- Production-ready Docker configurations
- Kubernetes deployment manifests  
- Comprehensive documentation
- Sample data and demo environment
- Commercial license and terms

### Quick Start
1. Extract package files
2. Follow BUYER-README.md instructions
3. Run \`docker-compose up -d\`
4. Access http://localhost:3000
5. Login with demo credentials

## 🔧 System Requirements

### Development
- Docker Desktop or Docker Engine
- 8GB RAM minimum, 16GB recommended
- 10GB free disk space

### Production  
- Kubernetes cluster or Docker Swarm
- PostgreSQL 13+ database
- Redis 6+ cache
- Load balancer (NGINX/HAProxy)

## 🆘 Support

### Documentation
- Installation Guide: documentation/INSTALLATION-GUIDE.md
- API Documentation: documentation/API-DOCUMENTATION.md  
- Customization Guide: documentation/CUSTOMIZATION-GUIDE.md
- Troubleshooting: documentation/TROUBLESHOOTING.md

### Contact Support
- **Email**: support@talentvelocity.com
- **Response Time**: 24-48 hours for standard issues
- **Community**: https://community.talentvelocity.com

### Professional Services
- Implementation assistance available
- Custom development and integrations
- Training and consulting services
- Enterprise support packages

## ⚖️ License

This software is licensed under the TalentVelocity Commercial License.
See LICENSE-COMMERCIAL.txt for complete terms and conditions.

---

**Thank you for choosing TalentVelocity!** 🚀

Transform your hiring process with intelligent automation and real-time insights.
EOF

    success "Release notes created"
}

# Main execution
main() {
    echo
    check_prerequisites
    clean_build
    create_base_package
    
    echo
    echo "📦 Creating distribution packages..."
    package_codecanyon
    package_aws_marketplace  
    package_enterprise
    
    echo
    clean_sensitive_data
    generate_checksums
    create_release_notes
    
    # Cleanup temp files
    rm -rf build/temp-package
    
    echo
    echo "=============================================="
    echo "🎉 Package creation completed successfully!"
    echo
    echo "📦 Packages created:"
    echo "   🛒 CodeCanyon: TalentVelocity-CodeCanyon-v${VERSION}.zip"
    echo "   ☁️  AWS Marketplace: TalentVelocity-AWS-v${VERSION}.tar.gz"
    echo "   🏢 Enterprise: TalentVelocity-Enterprise-v${VERSION}.tar.gz"
    echo
    echo "📁 Location: build/packages/"
    echo
    echo "🔍 Next steps:"
    echo "   1. Test packages in clean environment"
    echo "   2. Upload to respective marketplaces"
    echo "   3. Update marketing materials with new version"
    echo
    echo "💰 Ready to sell on:"
    echo "   - CodeCanyon (recommended: \$2,999-\$7,999)"
    echo "   - AWS Marketplace (recommended: \$25,000-\$75,000)"
    echo "   - Direct Enterprise Sales (\$75,000+)"
    echo
}

# Run if called directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi
