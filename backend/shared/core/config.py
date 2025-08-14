"""
Shared configuration for all backend services
"""
from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "NEWUST Platform"
    DEBUG: bool = False
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    ALLOWED_ORIGINS: List[str] = ["*"]
    
    # Database URLs
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/newust_db"
    MONGODB_URL: str = "mongodb://localhost:27017/newust_mongo"
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Message Queue
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672/"
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # External Services
    KEYCLOAK_URL: str = "http://localhost:8080"
    KEYCLOAK_REALM: str = "newust"
    KEYCLOAK_CLIENT_ID: str = "newust-backend"
    KEYCLOAK_CLIENT_SECRET: str = "your-keycloak-client-secret"
    
    # File Storage
    S3_BUCKET_NAME: str = "newust-documents"
    S3_REGION: str = "us-east-1"
    S3_ACCESS_KEY: Optional[str] = None
    S3_SECRET_KEY: Optional[str] = None
    
    # Email Configuration
    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_TLS: bool = True
    SMTP_SSL: bool = False
    
    # Monitoring
    PROMETHEUS_METRICS_ENABLED: bool = True
    OPENTELEMETRY_ENABLED: bool = True
    SENTRY_DSN: Optional[str] = None
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    
    # Cache
    CACHE_TTL: int = 300  # 5 minutes
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 100
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = 50
    MAX_PAGE_SIZE: int = 100
    
    # Background Tasks
    CELERY_TIMEZONE: str = "UTC"
    CELERY_ENABLE_UTC: bool = True
    
    # Feature Flags
    ENABLE_ASYNC_PROCESSING: bool = True
    ENABLE_AUDIT_LOGGING: bool = True
    ENABLE_NOTIFICATIONS: bool = True
    
    # Module-specific settings
    OPERATE_I_ENABLED: bool = True
    ORIGINATE_ENABLED: bool = True
    PROFILE_MANAGER_ENABLED: bool = True
    OPERATE_EXTERNAL_ENABLED: bool = True
    ADMIN_ENABLED: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create settings instance
settings = Settings()

# Database connection strings for different modules
DATABASE_URLS = {
    "operate_i": settings.DATABASE_URL.replace("/newust_db", "/operate_i_db"),
    "originate": settings.DATABASE_URL.replace("/newust_db", "/originate_db"), 
    "profile_manager": settings.MONGODB_URL + "_profiles",
    "operate_external": settings.ELASTICSEARCH_URL + "/operate_external",
    "admin": settings.DATABASE_URL.replace("/newust_db", "/admin_db"),
    "shared": settings.DATABASE_URL
}

# Module-specific configurations
MODULE_CONFIGS = {
    "operate_i": {
        "elasticsearch_index": "demands_supply",
        "mongodb_collection": "activity_logs",
        "s3_bucket": "operate-i-reports"
    },
    "originate": {
        "approval_timeout_hours": 48,
        "auto_escalation_enabled": True,
        "s3_bucket": "originate-reports"
    },
    "profile_manager": {
        "mongodb_database": "career_velocity",
        "resume_storage": "s3",
        "s3_bucket": "profile-resumes"
    },
    "operate_external": {
        "elasticsearch_index": "external_candidates",
        "mongodb_collection": "interview_logs",
        "s3_bucket": "external-reports"
    },
    "admin": {
        "session_timeout_minutes": 30,
        "max_failed_attempts": 5,
        "password_expiry_days": 90
    }
}
