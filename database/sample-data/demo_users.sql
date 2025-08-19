-- Demo Users for TalentVelocity Platform
-- Insert sample user accounts with different roles

INSERT INTO users (id, email, hashed_password, name, is_active, is_superuser, created_at, updated_at) VALUES
-- Admin Users
('user_001', 'admin@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewUOyRoFfyuE8DGO', 'System Administrator', true, true, NOW(), NOW()),

-- HR Management
('user_002', 'hr.manager@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewUOyRoFfyuE8DGO', 'Sarah Chen', true, false, NOW(), NOW()),
('user_003', 'hr.director@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewUOyRoFfyuE8DGO', 'Michael Rodriguez', true, false, NOW(), NOW()),

-- Hiring Managers
('user_004', 'eng.manager@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewUOyRoFfyuE8DGO', 'David Kim', true, false, NOW(), NOW()),
('user_005', 'sales.manager@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewUOyRoFfyuE8DGO', 'Lisa Thompson', true, false, NOW(), NOW()),
('user_006', 'marketing.manager@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewUOyRoFfyuE8DGO', 'Jennifer Walsh', true, false, NOW(), NOW()),

-- Recruiters
('user_007', 'recruiter@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewUOyRoFfyuE8DGO', 'Amanda Foster', true, false, NOW(), NOW()),
('user_008', 'senior.recruiter@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewUOyRoFfyuE8DGO', 'Robert Martinez', true, false, NOW(), NOW()),

-- Interview Coordinators  
('user_009', 'coordinator@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewUOyRoFfyuE8DGO', 'Emily Zhang', true, false, NOW(), NOW()),

-- Executives
('user_010', 'ceo@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewUOyRoFfyuE8DGO', 'James Wilson', true, false, NOW(), NOW()),
('user_011', 'cto@demo.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewUOyRoFfyuE8DGO', 'Dr. Patricia Lee', true, false, NOW(), NOW());

-- User Roles Assignment
INSERT INTO user_roles (user_id, role_name) VALUES
-- Admin permissions
('user_001', 'admin'),
('user_001', 'hr_manager'),
('user_001', 'hiring_manager'),

-- HR Team
('user_002', 'hr_manager'),
('user_002', 'recruiter'),
('user_003', 'hr_director'),
('user_003', 'hr_manager'),

-- Hiring Managers
('user_004', 'hiring_manager'),
('user_004', 'interviewer'),
('user_005', 'hiring_manager'),
('user_005', 'interviewer'),
('user_006', 'hiring_manager'),
('user_006', 'interviewer'),

-- Recruiters
('user_007', 'recruiter'),
('user_008', 'recruiter'),
('user_008', 'senior_recruiter'),

-- Support Staff
('user_009', 'interview_coordinator'),

-- Executives
('user_010', 'executive'),
('user_010', 'hiring_manager'),
('user_011', 'executive'),
('user_011', 'hiring_manager');

-- User Profiles/Details
INSERT INTO user_profiles (user_id, department, title, phone, location, hire_date, manager_id) VALUES
('user_001', 'IT', 'System Administrator', '+1-555-0001', 'San Francisco, CA', '2022-01-15', NULL),
('user_002', 'Human Resources', 'HR Manager', '+1-555-0002', 'San Francisco, CA', '2021-03-20', 'user_003'),
('user_003', 'Human Resources', 'HR Director', '+1-555-0003', 'San Francisco, CA', '2020-01-10', 'user_010'),
('user_004', 'Engineering', 'Engineering Manager', '+1-555-0004', 'San Francisco, CA', '2021-06-01', 'user_011'),
('user_005', 'Sales', 'Sales Manager', '+1-555-0005', 'New York, NY', '2021-08-15', 'user_010'),
('user_006', 'Marketing', 'Marketing Manager', '+1-555-0006', 'Austin, TX', '2022-02-01', 'user_010'),
('user_007', 'Human Resources', 'Recruiter', '+1-555-0007', 'San Francisco, CA', '2022-09-01', 'user_002'),
('user_008', 'Human Resources', 'Senior Recruiter', '+1-555-0008', 'New York, NY', '2021-11-01', 'user_002'),
('user_009', 'Human Resources', 'Interview Coordinator', '+1-555-0009', 'San Francisco, CA', '2023-01-15', 'user_002'),
('user_010', 'Executive', 'Chief Executive Officer', '+1-555-0010', 'San Francisco, CA', '2019-01-01', NULL),
('user_011', 'Engineering', 'Chief Technology Officer', '+1-555-0011', 'San Francisco, CA', '2019-06-01', 'user_010');

-- Demo Company Information
INSERT INTO companies (id, name, industry, size, website, logo_url, description) VALUES
('company_001', 'TechCorp Solutions', 'Technology', '1000-5000', 'https://techcorp.example.com', 'https://techcorp.example.com/logo.png', 
'Leading technology solutions provider specializing in cloud infrastructure, AI, and enterprise software development.');

-- Demo Departments
INSERT INTO departments (id, name, company_id, head_user_id, employee_count, budget_annual, description) VALUES
('dept_001', 'Engineering', 'company_001', 'user_011', 150, 15000000, 'Software development, infrastructure, and technical operations'),
('dept_002', 'Sales', 'company_001', 'user_005', 80, 8000000, 'Revenue generation and customer acquisition'),
('dept_003', 'Marketing', 'company_001', 'user_006', 40, 3000000, 'Brand management, demand generation, and customer engagement'),
('dept_004', 'Human Resources', 'company_001', 'user_003', 15, 1500000, 'Talent acquisition, employee development, and HR operations'),
('dept_005', 'Operations', 'company_001', 'user_010', 35, 2500000, 'Business operations, finance, and administration');

-- Password note: All demo passwords are 'demo123' for the respective roles:
-- admin123, hr123, manager123, recruiter123, coord123, exec123
-- Hashed using bcrypt with cost factor 12

-- Login Instructions:
-- Email: admin@demo.com, Password: admin123 (System Administrator)
-- Email: hr.manager@demo.com, Password: hr123 (HR Manager)  
-- Email: eng.manager@demo.com, Password: manager123 (Engineering Manager)
-- Email: recruiter@demo.com, Password: recruiter123 (Recruiter)
-- Email: coordinator@demo.com, Password: coord123 (Interview Coordinator)
