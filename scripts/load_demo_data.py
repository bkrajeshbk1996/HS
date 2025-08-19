#!/usr/bin/env python3
"""
TalentVelocity Demo Data Loader
Loads sample data for testing and demonstration purposes.
"""

import argparse
import asyncio
import json
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any
import sys
import os

# Add backend to path
sys.path.append('/app/backend')

from sqlalchemy.orm import Session
from shared.core.database import SessionLocal, engine
from shared.models.user import User
from operate_i.models.candidate import Candidate
from operate_i.models.demand import Demand
from operate_i.models.interview import Interview
from shared.core.auth import get_password_hash

# Demo data configuration
DEMO_CONFIG = {
    "company": {
        "name": "TechCorp Solutions",
        "industry": "Technology",
        "size": "1000-5000",
        "logo_url": "https://demo.talentvelocity.com/logo.png",
        "website": "https://techcorp.example.com"
    },
    "users": [
        {
            "email": "admin@demo.com",
            "password": "admin123",
            "name": "System Administrator",
            "role": "admin",
            "is_superuser": True
        },
        {
            "email": "hr.manager@demo.com", 
            "password": "hr123",
            "name": "Sarah Chen",
            "role": "hr_manager",
            "department": "Human Resources"
        },
        {
            "email": "eng.manager@demo.com",
            "password": "manager123", 
            "name": "David Kim",
            "role": "hiring_manager",
            "department": "Engineering"
        },
        {
            "email": "sales.manager@demo.com",
            "password": "manager123",
            "name": "Lisa Thompson", 
            "role": "hiring_manager",
            "department": "Sales"
        },
        {
            "email": "recruiter@demo.com",
            "password": "recruiter123",
            "name": "Amanda Foster",
            "role": "recruiter",
            "department": "Human Resources"
        },
        {
            "email": "coordinator@demo.com",
            "password": "coord123",
            "name": "Emily Zhang",
            "role": "interview_coordinator", 
            "department": "Human Resources"
        }
    ],
    "skills": [
        # Technical Skills
        "Python", "JavaScript", "TypeScript", "Java", "C++", "Go", "Rust",
        "React", "Vue.js", "Angular", "Node.js", "Django", "Flask", "FastAPI",
        "PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch",
        "AWS", "GCP", "Azure", "Docker", "Kubernetes", "Terraform",
        "Git", "CI/CD", "Jenkins", "GitLab", "GitHub Actions",
        
        # Soft Skills  
        "Leadership", "Communication", "Team Management", "Problem Solving",
        "Project Management", "Agile/Scrum", "Mentoring", "Public Speaking",
        "Strategic Planning", "Cross-functional Collaboration"
    ],
    "departments": ["Engineering", "Sales", "Marketing", "Human Resources", "Operations"],
    "locations": [
        "San Francisco, CA", "New York, NY", "Austin, TX", "Seattle, WA", 
        "Boston, MA", "Chicago, IL", "Denver, CO", "Remote", "Hybrid"
    ]
}

def create_demo_users(db: Session) -> Dict[str, str]:
    """Create demo user accounts"""
    user_ids = {}
    
    print("📝 Creating demo users...")
    
    for user_data in DEMO_CONFIG["users"]:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == user_data["email"]).first()
        if existing_user:
            print(f"   ⚠️  User {user_data['email']} already exists, skipping...")
            user_ids[user_data["role"]] = existing_user.id
            continue
            
        user = User(
            email=user_data["email"],
            hashed_password=get_password_hash(user_data["password"]),
            name=user_data["name"],
            is_active=True,
            is_superuser=user_data.get("is_superuser", False)
        )
        
        db.add(user)
        db.flush()  # Get the user ID
        
        user_ids[user_data["role"]] = user.id
        print(f"   ✅ Created user: {user_data['name']} ({user_data['email']})")
    
    db.commit()
    return user_ids

def create_demo_candidates(db: Session, count: int = 50) -> List[str]:
    """Create demo candidate profiles"""
    candidate_ids = []
    
    print(f"👥 Creating {count} demo candidates...")
    
    # Sample candidate data
    first_names = [
        "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda",
        "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
        "Thomas", "Sarah", "Christopher", "Karen", "Charles", "Nancy", "Daniel", "Lisa",
        "Matthew", "Betty", "Anthony", "Helen", "Mark", "Sandra", "Donald", "Donna",
        "Steven", "Carol", "Paul", "Ruth", "Andrew", "Sharon", "Joshua", "Michelle",
        "Kenneth", "Laura", "Kevin", "Sarah", "Brian", "Kimberly", "George", "Deborah",
        "Timothy", "Dorothy", "Ronald", "Lisa", "Jason", "Nancy", "Edward", "Karen"
    ]
    
    last_names = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
        "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
        "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
        "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill",
        "Flores", "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell"
    ]
    
    companies = [
        "Google", "Microsoft", "Amazon", "Apple", "Meta", "Netflix", "Tesla", "Uber", 
        "Airbnb", "Spotify", "Dropbox", "Slack", "Zoom", "Salesforce", "Adobe",
        "TechStartup Inc", "InnovateCorp", "FutureSystem", "DataDriven Ltd", "CloudFirst",
        "AI Solutions", "DevTools Co", "ScaleTech", "AgileWorks", "CodeCraft"
    ]
    
    roles = [
        "Software Engineer", "Senior Software Engineer", "Staff Engineer", "Principal Engineer",
        "Frontend Developer", "Backend Developer", "Full Stack Developer", "DevOps Engineer",
        "Data Scientist", "Product Manager", "Engineering Manager", "Technical Lead",
        "QA Engineer", "UX Designer", "Solutions Architect", "Security Engineer"
    ]
    
    for i in range(count):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        email = f"{name.lower().replace(' ', '.')}+{i}@email.com"
        
        # Generate realistic skill combination
        num_skills = random.randint(3, 8)
        candidate_skills = random.sample(DEMO_CONFIG["skills"], num_skills)
        
        candidate = Candidate(
            name=name,
            email=email,
            phone=f"+1-555-{random.randint(1000, 9999)}",
            location=random.choice(DEMO_CONFIG["locations"]),
            experience_years=random.randint(1, 15),
            current_company=random.choice(companies),
            current_role=random.choice(roles),
            skills=candidate_skills,
            status=random.choice(["new", "active", "in_process", "interviewed", "offered"]),
            source=random.choice(["LinkedIn", "Indeed", "Company Website", "Referral", "Recruiter"]),
            salary_expectations_min=random.randint(80, 200) * 1000,
            salary_expectations_max=random.randint(120, 300) * 1000,
            notes=f"Auto-generated demo candidate. Strong background in {', '.join(candidate_skills[:3])}."
        )
        
        db.add(candidate)
        db.flush()
        candidate_ids.append(candidate.id)
        
        if (i + 1) % 10 == 0:
            print(f"   ✅ Created {i + 1} candidates...")
    
    db.commit()
    print(f"   🎉 Successfully created {count} candidates!")
    return candidate_ids

def create_demo_demands(db: Session, user_ids: Dict[str, str], count: int = 25) -> List[str]:
    """Create demo job demands/openings"""
    demand_ids = []
    
    print(f"💼 Creating {count} demo job openings...")
    
    job_titles = {
        "Engineering": [
            "Senior Software Engineer", "Full Stack Developer", "DevOps Engineer",
            "Frontend Developer", "Backend Developer", "Principal Engineer", 
            "Engineering Manager", "Staff Engineer", "Technical Lead", "Solutions Architect"
        ],
        "Sales": [
            "Account Executive", "Sales Development Representative", "Sales Manager",
            "Enterprise Sales Rep", "Inside Sales Rep", "Sales Engineer",
            "Customer Success Manager", "Business Development Manager"
        ],
        "Marketing": [
            "Product Marketing Manager", "Digital Marketing Manager", "Content Marketing Specialist",
            "Marketing Manager", "Growth Marketing Manager", "Brand Manager",
            "Marketing Operations Manager", "Demand Generation Manager"
        ]
    }
    
    for i in range(count):
        department = random.choice(["Engineering", "Sales", "Marketing"])
        title = random.choice(job_titles[department])
        
        # Select appropriate hiring manager
        if department == "Engineering":
            hiring_manager_id = user_ids.get("hiring_manager", user_ids.get("admin"))
        elif department == "Sales":
            hiring_manager_id = user_ids.get("hiring_manager", user_ids.get("admin"))
        else:
            hiring_manager_id = user_ids.get("hiring_manager", user_ids.get("admin"))
        
        # Generate relevant skills for the role
        if department == "Engineering":
            relevant_skills = ["Python", "JavaScript", "React", "AWS", "Docker", "PostgreSQL", "Git"]
        elif department == "Sales":
            relevant_skills = ["CRM", "Salesforce", "Lead Generation", "B2B Sales", "Communication"]
        else:  # Marketing
            relevant_skills = ["Content Marketing", "SEO", "Analytics", "Social Media", "Campaign Management"]
        
        required_skills = random.sample(relevant_skills, random.randint(3, 5))
        
        demand = Demand(
            title=title,
            department=department,
            location=random.choice(DEMO_CONFIG["locations"]),
            employment_type=random.choice(["Full-time", "Contract", "Part-time"]),
            salary_min=random.randint(80, 150) * 1000,
            salary_max=random.randint(120, 250) * 1000,
            required_skills=required_skills,
            experience_required=f"{random.randint(2, 8)}+ years",
            description=f"We are seeking a talented {title} to join our {department} team. This role involves working with cutting-edge technology and collaborating with a dynamic team to deliver exceptional results.",
            urgency=random.choice(["Low", "Medium", "High", "Critical"]),
            status=random.choice(["Open", "On Hold", "Filled", "Cancelled"]),
            hiring_manager_id=hiring_manager_id,
            created_by_id=user_ids.get("recruiter", user_ids.get("admin"))
        )
        
        db.add(demand)
        db.flush()
        demand_ids.append(demand.id)
        
        if (i + 1) % 5 == 0:
            print(f"   ✅ Created {i + 1} job openings...")
    
    db.commit()
    print(f"   🎉 Successfully created {count} job openings!")
    return demand_ids

def create_demo_interviews(db: Session, candidate_ids: List[str], demand_ids: List[str], user_ids: Dict[str, str], count: int = 30):
    """Create demo interview records"""
    
    print(f"🎤 Creating {count} demo interviews...")
    
    interview_types = ["Phone Screen", "Technical", "Behavioral", "Panel", "Final"]
    statuses = ["Scheduled", "In Progress", "Completed", "Cancelled", "No Show"]
    
    feedback_samples = [
        "Excellent technical skills and problem-solving ability. Strong communication and culture fit.",
        "Good technical foundation but needs improvement in system design. Positive attitude.",
        "Outstanding candidate with deep expertise. Highly recommended for hire.",
        "Solid performer with good potential. Some gaps in advanced concepts but trainable.",
        "Exceptional communication skills and leadership potential. Great culture fit.",
        "Strong technical background but limited experience with our tech stack.",
        "Impressive problem-solving approach and attention to detail.",
        "Good candidate but may be overqualified for this position."
    ]
    
    for i in range(count):
        # Random selection of candidate and demand
        candidate_id = random.choice(candidate_ids)
        demand_id = random.choice(demand_ids)
        
        # Interview scheduled within last 60 days or next 30 days
        days_offset = random.randint(-60, 30)
        scheduled_time = datetime.now() + timedelta(days=days_offset)
        
        status = random.choice(statuses)
        feedback = None
        rating = None
        recommendation = None
        
        # Add feedback for completed interviews
        if status == "Completed":
            feedback = random.choice(feedback_samples)
            rating = round(random.uniform(2.0, 5.0), 1)
            recommendation = random.choice(["Strong Hire", "Hire", "No Hire", "Strong No Hire"])
        
        interview = Interview(
            candidate_id=candidate_id,
            demand_id=demand_id,
            interviewer_id=random.choice(list(user_ids.values())),
            interview_type=random.choice(interview_types),
            scheduled_time=scheduled_time,
            duration_minutes=random.choice([30, 45, 60, 90]),
            status=status,
            feedback=feedback,
            rating=rating,
            recommendation=recommendation,
            meeting_link=f"https://zoom.us/j/{random.randint(100000000, 999999999)}" if random.choice([True, False]) else None
        )
        
        db.add(interview)
        
        if (i + 1) % 10 == 0:
            print(f"   ✅ Created {i + 1} interviews...")
    
    db.commit()
    print(f"   🎉 Successfully created {count} interviews!")

def load_sample_data(data_types: List[str] = None):
    """Main function to load demo data"""
    
    if data_types is None:
        data_types = ["users", "candidates", "demands", "interviews"]
    
    print("🚀 Starting TalentVelocity Demo Data Load...")
    print("=" * 50)
    
    db = SessionLocal()
    
    try:
        user_ids = {}
        candidate_ids = []
        demand_ids = []
        
        # Create users first (required for other data)
        if "users" in data_types:
            user_ids = create_demo_users(db)
        
        # Create candidates
        if "candidates" in data_types:
            candidate_ids = create_demo_candidates(db, count=50)
        
        # Create job demands
        if "demands" in data_types:
            demand_ids = create_demo_demands(db, user_ids, count=25)
        
        # Create interviews (requires candidates and demands)
        if "interviews" in data_types and candidate_ids and demand_ids:
            create_demo_interviews(db, candidate_ids, demand_ids, user_ids, count=30)
        
        print("\n" + "=" * 50)
        print("✅ Demo data loading completed successfully!")
        print("\n📊 Summary:")
        print(f"   👥 Users: {len(user_ids)}")
        print(f"   🎯 Candidates: {len(candidate_ids)}")
        print(f"   💼 Job Openings: {len(demand_ids)}")
        print(f"   🎤 Interviews: 30 (if selected)")
        
        print("\n🔐 Demo Login Credentials:")
        print("   Admin: admin@demo.com / admin123")
        print("   HR Manager: hr.manager@demo.com / hr123") 
        print("   Hiring Manager: eng.manager@demo.com / manager123")
        print("   Recruiter: recruiter@demo.com / recruiter123")
        print("   Coordinator: coordinator@demo.com / coord123")
        
        print("\n🌐 Access your TalentVelocity demo at: http://localhost:3000")
        
    except Exception as e:
        print(f"❌ Error loading demo data: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()

def main():
    """Command line interface"""
    parser = argparse.ArgumentParser(description="Load TalentVelocity demo data")
    parser.add_argument(
        "--users", 
        action="store_true", 
        help="Load demo user accounts"
    )
    parser.add_argument(
        "--candidates", 
        action="store_true",
        help="Load demo candidate profiles"
    )
    parser.add_argument(
        "--demands",
        action="store_true", 
        help="Load demo job openings"
    )
    parser.add_argument(
        "--interviews",
        action="store_true",
        help="Load demo interview records"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Load all demo data types"
    )
    parser.add_argument(
        "--count",
        type=int,
        default=50,
        help="Number of records to create (for candidates/demands)"
    )
    
    args = parser.parse_args()
    
    # Determine what data to load
    data_types = []
    if args.all:
        data_types = ["users", "candidates", "demands", "interviews"]
    else:
        if args.users:
            data_types.append("users")
        if args.candidates:
            data_types.append("candidates")  
        if args.demands:
            data_types.append("demands")
        if args.interviews:
            data_types.append("interviews")
    
    # Default to all if nothing specified
    if not data_types:
        data_types = ["users", "candidates", "demands", "interviews"]
    
    load_sample_data(data_types)

if __name__ == "__main__":
    main()
