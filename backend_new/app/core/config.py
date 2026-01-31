"""Application configuration."""
from pydantic_settings import BaseSettings
from typing import List, Optional
import secrets


class Settings(BaseSettings):
    """Application settings."""
    
    # Project Information
    PROJECT_NAME: str = "AI KOL Management System"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "AI-powered KOL selection and management platform"
    API_V1_PREFIX: str = "/api/v1"
    
    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Security
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"
    
    # Database
    DATABASE_URL: str = "postgresql://kol_admin:kol_password_2024@localhost:5432/kol_management"
    
    # Redis
    REDIS_URL: Optional[str] = None
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "https://app-preview-fc224842eda0b30a6078e58a4c79425c.codebanana.com",
        "https://*.codebanana.com",
        "https://*.vercel.app"
    ]
    
    # AI Configuration
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_TEMPERATURE: float = 0.7
    
    QWEN_API_KEY: Optional[str] = None
    QWEN_MODEL: str = "qwen-turbo"
    
    # Data Extraction
    BROWSER_AUTOMATION_ENABLED: bool = False
    DATA_EXTRACTION_RATE_LIMIT: int = 50  # per day
    DATA_EXTRACTION_DELAY_MIN: int = 10  # seconds
    DATA_EXTRACTION_DELAY_MAX: int = 30  # seconds
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: List[str] = [".xlsx", ".xls", ".csv"]
    UPLOAD_DIR: str = "uploads"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Cache TTL (seconds)
    CACHE_TTL_DEFAULT: int = 300
    CACHE_TTL_KOL_DATA: int = 3600
    CACHE_TTL_PROJECT_LIST: int = 60
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()