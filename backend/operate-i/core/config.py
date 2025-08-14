"""
Configuration settings for Operate-I API
"""
from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Operate-I API"
    DEBUG: bool = False
    VERSION: str = "1.0.0"
    
    # Security
    SECRET_KEY: str = "your-secret-key-here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3001", "http://localhost:3000"]
    
    # Databases
    DATABASE_URL: str = "postgresql://postgres:postgres123@localhost:5432/operate_i"
    MONGODB_URL: str = "mongodb://localhost:27017/operate_i"
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    REDIS_URL: str = "redis://localhost:6379"
    
    # Message Queue
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672/"
    
    # Authentication
    KEYCLOAK_URL: str = "http://localhost:8080"
    KEYCLOAK_REALM: str = "newust"
    KEYCLOAK_CLIENT_ID: str = "operate-i"
    KEYCLOAK_CLIENT_SECRET: Optional[str] = None
    
    # Email
    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_USE_TLS: bool = True
    
    # File Storage
    S3_ENDPOINT: Optional[str] = None
    S3_ACCESS_KEY: Optional[str] = None
    S3_SECRET_KEY: Optional[str] = None
    S3_BUCKET: str = "operate-i-files"
    
    # External APIs
    UST_INTEGRATION_URL: str = "http://localhost:8100"
    RIPPLE_HIRE_URL: Optional[str] = None
    BEELINE_URL: Optional[str] = None
    
    # Monitoring
    PROMETHEUS_PORT: int = 8001
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
