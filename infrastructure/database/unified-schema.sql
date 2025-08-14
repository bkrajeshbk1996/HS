-- NEW UST Platform - Unified Database Schema
-- Optimized for performance, scalability, and multi-tenancy

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";
CREATE EXTENSION IF NOT EXISTS "pg_cron";
CREATE EXTENSION IF NOT EXISTS "btree_gin";
CREATE EXTENSION IF NOT EXISTS "btree_gist";

-- Create schemas
CREATE SCHEMA IF NOT EXISTS core;
CREATE SCHEMA IF NOT EXISTS operate_i;
CREATE SCHEMA IF NOT EXISTS originate;
CREATE SCHEMA IF NOT EXISTS profile_manager;
CREATE SCHEMA IF NOT EXISTS operate_external;
CREATE SCHEMA IF NOT EXISTS admin;
CREATE SCHEMA IF NOT EXISTS analytics;

-- Core enums
CREATE TYPE user_status AS ENUM ('active', 'inactive', 'suspended', 'pending');
CREATE TYPE audit_action AS ENUM ('create', 'update', 'delete', 'view', 'login', 'logout');
CREATE TYPE demand_status AS ENUM ('open', 'in_progress', 'partially_filled', 'filled', 'cancelled', 'on_hold');
CREATE TYPE demand_priority AS ENUM ('low', 'medium', 'high', 'critical');
CREATE TYPE interview_status AS ENUM ('scheduled', 'in_progress', 'completed', 'cancelled', 'rescheduled');
CREATE TYPE allocation_status AS ENUM ('pending', 'allocated', 'rejected', 'withdrawn');

-- =====================================================
-- CORE UNIFIED TABLES
-- =====================================================

-- Tenants (Multi-tenancy support)
CREATE TABLE core.tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    domain VARCHAR(255),
    settings JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Unified user management
CREATE TABLE core.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    username VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    phone VARCHAR(20),
    department VARCHAR(100),
    designation VARCHAR(100),
    manager_id UUID REFERENCES core.users(id),
    status user_status DEFAULT 'active',
    last_login TIMESTAMPTZ,
    profile_data JSONB DEFAULT '{}',
    preferences JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID REFERENCES core.users(id),
    UNIQUE(tenant_id, username),
    UNIQUE(tenant_id, email)
);

-- Unified roles and permissions
CREATE TABLE core.roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    name VARCHAR(100) NOT NULL,
    code VARCHAR(50) NOT NULL,
    description TEXT,
    permissions JSONB DEFAULT '{}',
    is_system BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(tenant_id, code)
);

CREATE TABLE core.user_roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES core.users(id),
    role_id UUID NOT NULL REFERENCES core.roles(id),
    assigned_by UUID REFERENCES core.users(id),
    assigned_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT true,
    UNIQUE(user_id, role_id)
);

-- Unified audit logging (partitioned by date)
CREATE TABLE core.audit_logs (
    id UUID DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL,
    user_id UUID REFERENCES core.users(id),
    session_id VARCHAR(255),
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID NOT NULL,
    action audit_action NOT NULL,
    old_values JSONB,
    new_values JSONB,
    ip_address INET,
    user_agent TEXT,
    request_id VARCHAR(255),
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (id, timestamp)
) PARTITION BY RANGE (timestamp);

-- Master data unification
CREATE TABLE core.master_data (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    category VARCHAR(100) NOT NULL, -- skills, locations, departments, etc.
    type VARCHAR(100) NOT NULL,     -- technical, soft, functional, etc.
    code VARCHAR(100) NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    parent_id UUID REFERENCES core.master_data(id),
    sort_order INTEGER DEFAULT 0,
    attributes JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(tenant_id, category, type, code)
);

-- Configuration management
CREATE TABLE core.configurations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES core.tenants(id),
    module VARCHAR(100) NOT NULL,
    key VARCHAR(255) NOT NULL,
    value JSONB NOT NULL,
    description TEXT,
    is_encrypted BOOLEAN DEFAULT false,
    is_system BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(tenant_id, module, key)
);

-- Event store for event sourcing
CREATE TABLE core.events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL,
    aggregate_id UUID NOT NULL,
    aggregate_type VARCHAR(100) NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    event_data JSONB NOT NULL,
    event_version INTEGER NOT NULL,
    user_id UUID REFERENCES core.users(id),
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    correlation_id UUID,
    causation_id UUID
);

-- =====================================================
-- OPERATE-I DOMAIN TABLES
-- =====================================================

-- Demands (partitioned by tenant for performance)
CREATE TABLE operate_i.demands (
    id UUID DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    demand_id VARCHAR(100) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    department VARCHAR(100),
    hiring_manager_id UUID NOT NULL REFERENCES core.users(id),
    status demand_status DEFAULT 'open',
    priority demand_priority DEFAULT 'medium',
    requirements JSONB NOT NULL,
    positions_required INTEGER DEFAULT 1,
    positions_filled INTEGER DEFAULT 0,
    project_id UUID,
    account_id UUID,
    budget_allocated DECIMAL(15,2),
    currency VARCHAR(3) DEFAULT 'USD',
    target_date TIMESTAMPTZ,
    closure_date TIMESTAMPTZ,
    external_vendors JSONB DEFAULT '[]',
    external_demand_ids JSONB DEFAULT '{}',
    tags JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    created_by UUID NOT NULL REFERENCES core.users(id),
    updated_by UUID REFERENCES core.users(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (id, tenant_id),
    UNIQUE(tenant_id, demand_id)
) PARTITION BY HASH (tenant_id);

-- Create partitions for demands
CREATE TABLE operate_i.demands_part_0 PARTITION OF operate_i.demands
FOR VALUES WITH (modulus 4, remainder 0);
CREATE TABLE operate_i.demands_part_1 PARTITION OF operate_i.demands
FOR VALUES WITH (modulus 4, remainder 1);
CREATE TABLE operate_i.demands_part_2 PARTITION OF operate_i.demands
FOR VALUES WITH (modulus 4, remainder 2);
CREATE TABLE operate_i.demands_part_3 PARTITION OF operate_i.demands
FOR VALUES WITH (modulus 4, remainder 3);

-- Candidates (for internal talent)
CREATE TABLE operate_i.candidates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    user_id UUID NOT NULL REFERENCES core.users(id),
    employee_id VARCHAR(100),
    skills JSONB DEFAULT '[]',
    experience_years INTEGER DEFAULT 0,
    availability_status VARCHAR(50) DEFAULT 'available',
    location_preferences JSONB DEFAULT '[]',
    current_project VARCHAR(255),
    notice_period INTEGER DEFAULT 0,
    performance_rating DECIMAL(3,2),
    last_evaluation_date DATE,
    certifications JSONB DEFAULT '[]',
    languages JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(tenant_id, user_id)
);

-- Interviews
CREATE TABLE operate_i.interviews (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    demand_id UUID NOT NULL,
    candidate_id UUID NOT NULL REFERENCES operate_i.candidates(id),
    interviewer_id UUID NOT NULL REFERENCES core.users(id),
    round_number INTEGER DEFAULT 1,
    interview_type VARCHAR(50) DEFAULT 'technical',
    status interview_status DEFAULT 'scheduled',
    scheduled_at TIMESTAMPTZ,
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    duration_minutes INTEGER,
    feedback JSONB DEFAULT '{}',
    score DECIMAL(3,2),
    recommendation VARCHAR(50),
    notes TEXT,
    next_round BOOLEAN DEFAULT false,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    FOREIGN KEY (tenant_id, demand_id) REFERENCES operate_i.demands(tenant_id, id)
);

-- Allocations
CREATE TABLE operate_i.allocations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    demand_id UUID NOT NULL,
    candidate_id UUID NOT NULL REFERENCES operate_i.candidates(id),
    allocation_type VARCHAR(50) DEFAULT 'full', -- full, partial
    percentage INTEGER DEFAULT 100,
    start_date DATE,
    end_date DATE,
    status allocation_status DEFAULT 'pending',
    approved_by UUID REFERENCES core.users(id),
    approved_at TIMESTAMPTZ,
    billing_rate DECIMAL(10,2),
    external_vendor VARCHAR(100),
    external_allocation_id VARCHAR(255),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    FOREIGN KEY (tenant_id, demand_id) REFERENCES operate_i.demands(tenant_id, id)
);

-- Matching scores (for AI/ML matching)
CREATE TABLE operate_i.matching_scores (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    demand_id UUID NOT NULL,
    candidate_id UUID NOT NULL REFERENCES operate_i.candidates(id),
    overall_score DECIMAL(5,4),
    skill_score DECIMAL(5,4),
    experience_score DECIMAL(5,4),
    location_score DECIMAL(5,4),
    availability_score DECIMAL(5,4),
    cultural_fit_score DECIMAL(5,4),
    factors JSONB DEFAULT '{}',
    algorithm_version VARCHAR(50),
    calculated_at TIMESTAMPTZ DEFAULT NOW(),
    FOREIGN KEY (tenant_id, demand_id) REFERENCES operate_i.demands(tenant_id, id),
    UNIQUE(tenant_id, demand_id, candidate_id)
);

-- =====================================================
-- ORIGINATE DOMAIN TABLES
-- =====================================================

-- Service Orders
CREATE TABLE originate.service_orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    so_number VARCHAR(100) UNIQUE NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    type VARCHAR(50) DEFAULT 'new_hire',
    status VARCHAR(50) DEFAULT 'draft',
    priority demand_priority DEFAULT 'medium',
    requester_id UUID NOT NULL REFERENCES core.users(id),
    approver_id UUID REFERENCES core.users(id),
    department VARCHAR(100),
    project_id UUID,
    account_id UUID,
    budget_allocated DECIMAL(15,2),
    currency VARCHAR(3) DEFAULT 'USD',
    target_delivery_date TIMESTAMPTZ,
    actual_delivery_date TIMESTAMPTZ,
    requirements JSONB NOT NULL,
    approval_workflow JSONB DEFAULT '{}',
    external_integrations JSONB DEFAULT '{}',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID NOT NULL REFERENCES core.users(id)
);

-- Service Order approvals
CREATE TABLE originate.so_approvals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    service_order_id UUID NOT NULL REFERENCES originate.service_orders(id),
    approver_id UUID NOT NULL REFERENCES core.users(id),
    level INTEGER DEFAULT 1,
    status VARCHAR(50) DEFAULT 'pending',
    approved_at TIMESTAMPTZ,
    rejected_at TIMESTAMPTZ,
    comments TEXT,
    delegation_to UUID REFERENCES core.users(id),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- PROFILE MANAGER TABLES (MongoDB-style in PostgreSQL)
-- =====================================================

-- User profiles (career data)
CREATE TABLE profile_manager.user_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    user_id UUID NOT NULL REFERENCES core.users(id),
    employee_id VARCHAR(100),
    career_stream VARCHAR(100),
    role_family VARCHAR(100),
    current_role VARCHAR(100),
    career_level INTEGER DEFAULT 1,
    skills JSONB DEFAULT '[]',
    career_goals JSONB DEFAULT '{}',
    recommended_paths JSONB DEFAULT '[]',
    performance_history JSONB DEFAULT '[]',
    learning_progress JSONB DEFAULT '{}',
    mentoring_info JSONB DEFAULT '{}',
    resume_url TEXT,
    portfolio_urls JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(tenant_id, user_id)
);

-- Career paths
CREATE TABLE profile_manager.career_paths (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    role_family VARCHAR(100),
    career_stream VARCHAR(100),
    levels JSONB NOT NULL, -- Array of career levels with requirements
    skills_progression JSONB DEFAULT '{}',
    typical_duration_months INTEGER,
    prerequisites JSONB DEFAULT '[]',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Skill assessments
CREATE TABLE profile_manager.skill_assessments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    user_id UUID NOT NULL REFERENCES core.users(id),
    skill_id UUID NOT NULL,
    skill_name VARCHAR(255) NOT NULL,
    proficiency_level VARCHAR(50), -- beginner, intermediate, advanced, expert
    assessment_score DECIMAL(5,2),
    assessment_type VARCHAR(50), -- self, manager, peer, test
    assessor_id UUID REFERENCES core.users(id),
    assessment_date DATE DEFAULT CURRENT_DATE,
    expiry_date DATE,
    verification_status VARCHAR(50) DEFAULT 'unverified',
    evidence_urls JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- ANALYTICS AND REPORTING TABLES
-- =====================================================

-- Materialized views for analytics
CREATE MATERIALIZED VIEW analytics.demand_analytics AS
SELECT 
    d.tenant_id,
    d.department,
    d.status,
    d.priority,
    COUNT(*) as total_demands,
    AVG(EXTRACT(EPOCH FROM (d.closure_date - d.created_at))/86400) as avg_closure_days,
    SUM(d.positions_required) as total_positions,
    SUM(d.positions_filled) as total_filled,
    ROUND(SUM(d.positions_filled)::DECIMAL / NULLIF(SUM(d.positions_required), 0) * 100, 2) as fill_rate
FROM operate_i.demands d
WHERE d.created_at >= CURRENT_DATE - INTERVAL '90 days'
GROUP BY d.tenant_id, d.department, d.status, d.priority;

CREATE UNIQUE INDEX ON analytics.demand_analytics (tenant_id, department, status, priority);

-- Time series tables for metrics
CREATE TABLE analytics.metrics_timeseries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id),
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(15,4) NOT NULL,
    dimensions JSONB DEFAULT '{}',
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW()
) PARTITION BY RANGE (timestamp);

-- =====================================================
-- INDEXES FOR PERFORMANCE OPTIMIZATION
-- =====================================================

-- Core users indexes
CREATE INDEX CONCURRENTLY idx_users_tenant_status ON core.users (tenant_id, status);
CREATE INDEX CONCURRENTLY idx_users_email ON core.users USING HASH (email);
CREATE INDEX CONCURRENTLY idx_users_manager ON core.users (manager_id) WHERE manager_id IS NOT NULL;
CREATE INDEX CONCURRENTLY idx_users_profile_gin ON core.users USING GIN (profile_data);

-- Audit logs indexes
CREATE INDEX CONCURRENTLY idx_audit_logs_tenant_entity ON core.audit_logs (tenant_id, entity_type, entity_id);
CREATE INDEX CONCURRENTLY idx_audit_logs_user_time ON core.audit_logs (user_id, timestamp);
CREATE INDEX CONCURRENTLY idx_audit_logs_action ON core.audit_logs (action, timestamp);

-- Master data indexes
CREATE INDEX CONCURRENTLY idx_master_data_tenant_category ON core.master_data (tenant_id, category, type);
CREATE INDEX CONCURRENTLY idx_master_data_parent ON core.master_data (parent_id) WHERE parent_id IS NOT NULL;
CREATE INDEX CONCURRENTLY idx_master_data_attributes_gin ON core.master_data USING GIN (attributes);

-- Demands indexes
CREATE INDEX CONCURRENTLY idx_demands_tenant_status_priority ON operate_i.demands (tenant_id, status, priority);
CREATE INDEX CONCURRENTLY idx_demands_hiring_manager ON operate_i.demands (hiring_manager_id, status);
CREATE INDEX CONCURRENTLY idx_demands_target_date ON operate_i.demands (target_date) WHERE target_date IS NOT NULL;
CREATE INDEX CONCURRENTLY idx_demands_requirements_gin ON operate_i.demands USING GIN (requirements);
CREATE INDEX CONCURRENTLY idx_demands_created_at ON operate_i.demands (created_at);

-- Candidates indexes
CREATE INDEX CONCURRENTLY idx_candidates_tenant_availability ON operate_i.candidates (tenant_id, availability_status);
CREATE INDEX CONCURRENTLY idx_candidates_skills_gin ON operate_i.candidates USING GIN (skills);
CREATE INDEX CONCURRENTLY idx_candidates_location_gin ON operate_i.candidates USING GIN (location_preferences);

-- Interviews indexes
CREATE INDEX CONCURRENTLY idx_interviews_demand_candidate ON operate_i.interviews (demand_id, candidate_id);
CREATE INDEX CONCURRENTLY idx_interviews_interviewer_date ON operate_i.interviews (interviewer_id, scheduled_at);
CREATE INDEX CONCURRENTLY idx_interviews_status_date ON operate_i.interviews (status, scheduled_at);

-- Matching scores indexes
CREATE INDEX CONCURRENTLY idx_matching_scores_demand_score ON operate_i.matching_scores (demand_id, overall_score DESC);
CREATE INDEX CONCURRENTLY idx_matching_scores_candidate ON operate_i.matching_scores (candidate_id, overall_score DESC);
CREATE INDEX CONCURRENTLY idx_matching_scores_calculated ON operate_i.matching_scores (calculated_at);

-- Profile manager indexes
CREATE INDEX CONCURRENTLY idx_user_profiles_career_stream ON profile_manager.user_profiles (career_stream, career_level);
CREATE INDEX CONCURRENTLY idx_user_profiles_skills_gin ON profile_manager.user_profiles USING GIN (skills);
CREATE INDEX CONCURRENTLY idx_skill_assessments_user_skill ON profile_manager.skill_assessments (user_id, skill_id, assessment_date);

-- =====================================================
-- TRIGGERS AND FUNCTIONS
-- =====================================================

-- Updated timestamp trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply updated_at triggers to relevant tables
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON core.users 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_demands_updated_at BEFORE UPDATE ON operate_i.demands 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_candidates_updated_at BEFORE UPDATE ON operate_i.candidates 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Audit trigger function
CREATE OR REPLACE FUNCTION audit_trigger_function()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO core.audit_logs (tenant_id, entity_type, entity_id, action, new_values, user_id)
        VALUES (NEW.tenant_id, TG_TABLE_NAME, NEW.id, 'create', to_jsonb(NEW), NEW.created_by);
        RETURN NEW;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO core.audit_logs (tenant_id, entity_type, entity_id, action, old_values, new_values, user_id)
        VALUES (NEW.tenant_id, TG_TABLE_NAME, NEW.id, 'update', to_jsonb(OLD), to_jsonb(NEW), NEW.updated_by);
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        INSERT INTO core.audit_logs (tenant_id, entity_type, entity_id, action, old_values, user_id)
        VALUES (OLD.tenant_id, TG_TABLE_NAME, OLD.id, 'delete', to_jsonb(OLD), OLD.updated_by);
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

-- Apply audit triggers
CREATE TRIGGER audit_demands_trigger AFTER INSERT OR UPDATE OR DELETE ON operate_i.demands
    FOR EACH ROW EXECUTE FUNCTION audit_trigger_function();

CREATE TRIGGER audit_candidates_trigger AFTER INSERT OR UPDATE OR DELETE ON operate_i.candidates
    FOR EACH ROW EXECUTE FUNCTION audit_trigger_function();

-- =====================================================
-- PARTITION MANAGEMENT
-- =====================================================

-- Function to create monthly partitions for audit logs
CREATE OR REPLACE FUNCTION create_monthly_audit_partition(
    start_date DATE
) RETURNS VOID AS $$
DECLARE
    partition_name TEXT;
    end_date DATE;
BEGIN
    partition_name := 'audit_logs_' || to_char(start_date, 'YYYY_MM');
    end_date := start_date + INTERVAL '1 month';
    
    EXECUTE format('CREATE TABLE IF NOT EXISTS core.%I PARTITION OF core.audit_logs
                   FOR VALUES FROM (%L) TO (%L)',
                   partition_name, start_date, end_date);
    
    -- Create indexes on the new partition
    EXECUTE format('CREATE INDEX IF NOT EXISTS idx_%I_tenant_entity 
                   ON core.%I (tenant_id, entity_type, entity_id)',
                   partition_name, partition_name);
END;
$$ LANGUAGE plpgsql;

-- Schedule automatic partition creation
SELECT cron.schedule('create-audit-partitions', '0 0 1 * *', 
    'SELECT create_monthly_audit_partition(date_trunc(''month'', CURRENT_DATE + INTERVAL ''1 month'')::date)');

-- Function to create metrics time series partitions
CREATE OR REPLACE FUNCTION create_daily_metrics_partition(
    start_date DATE
) RETURNS VOID AS $$
DECLARE
    partition_name TEXT;
    end_date DATE;
BEGIN
    partition_name := 'metrics_timeseries_' || to_char(start_date, 'YYYY_MM_DD');
    end_date := start_date + INTERVAL '1 day';
    
    EXECUTE format('CREATE TABLE IF NOT EXISTS analytics.%I PARTITION OF analytics.metrics_timeseries
                   FOR VALUES FROM (%L) TO (%L)',
                   partition_name, start_date, end_date);
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- INITIAL DATA SETUP
-- =====================================================

-- Create default tenant
INSERT INTO core.tenants (id, name, code, domain) 
VALUES (gen_random_uuid(), 'Default Tenant', 'default', 'default.newust.com')
ON CONFLICT (code) DO NOTHING;

-- Create system roles
INSERT INTO core.roles (tenant_id, name, code, description, permissions, is_system) 
SELECT t.id, 'Super Admin', 'super_admin', 'System administrator with full access', 
       '{"operate_i": ["*"], "originate": ["*"], "profile_manager": ["*"], "operate_external": ["*"], "admin": ["*"]}', true
FROM core.tenants t WHERE t.code = 'default'
ON CONFLICT (tenant_id, code) DO NOTHING;

INSERT INTO core.roles (tenant_id, name, code, description, permissions, is_system)
SELECT t.id, 'Hiring Manager', 'hiring_manager', 'Hiring manager role',
       '{"operate_i": ["read", "write"], "originate": ["read", "write"]}', true
FROM core.tenants t WHERE t.code = 'default'
ON CONFLICT (tenant_id, code) DO NOTHING;

-- Create master data categories
INSERT INTO core.master_data (tenant_id, category, type, code, name, description)
SELECT t.id, 'skills', 'technical', 'python', 'Python', 'Python programming language'
FROM core.tenants t WHERE t.code = 'default'
ON CONFLICT (tenant_id, category, type, code) DO NOTHING;

INSERT INTO core.master_data (tenant_id, category, type, code, name, description)
SELECT t.id, 'skills', 'technical', 'java', 'Java', 'Java programming language'
FROM core.tenants t WHERE t.code = 'default'
ON CONFLICT (tenant_id, category, type, code) DO NOTHING;

INSERT INTO core.master_data (tenant_id, category, type, code, name, description)
SELECT t.id, 'locations', 'city', 'bangalore', 'Bangalore', 'Bangalore, India'
FROM core.tenants t WHERE t.code = 'default'
ON CONFLICT (tenant_id, category, type, code) DO NOTHING;

-- Create initial partitions for audit logs (current month and next month)
SELECT create_monthly_audit_partition(date_trunc('month', CURRENT_DATE)::date);
SELECT create_monthly_audit_partition(date_trunc('month', CURRENT_DATE + INTERVAL '1 month')::date);

-- Refresh materialized views
REFRESH MATERIALIZED VIEW analytics.demand_analytics;

-- Grant permissions
GRANT USAGE ON SCHEMA core TO newust_app;
GRANT USAGE ON SCHEMA operate_i TO newust_app;
GRANT USAGE ON SCHEMA originate TO newust_app;
GRANT USAGE ON SCHEMA profile_manager TO newust_app;
GRANT USAGE ON SCHEMA operate_external TO newust_app;
GRANT USAGE ON SCHEMA admin TO newust_app;
GRANT USAGE ON SCHEMA analytics TO newust_app;

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA core TO newust_app;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA operate_i TO newust_app;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA originate TO newust_app;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA profile_manager TO newust_app;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA operate_external TO newust_app;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA admin TO newust_app;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA analytics TO newust_app;

GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA core TO newust_app;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA operate_i TO newust_app;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA originate TO newust_app;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA profile_manager TO newust_app;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA operate_external TO newust_app;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA admin TO newust_app;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA analytics TO newust_app;
