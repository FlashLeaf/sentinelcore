from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application configuration settings."""
    
    # Database
    database_url: str = "sqlite:///./sentinelcore.db"
    database_encryption_key: str = "CHANGE-THIS-IN-PRODUCTION-USE-generate_key.py"
    
    # Azure Configuration
    azure_tenant_id: Optional[str] = None
    azure_client_id: Optional[str] = None
    azure_client_secret: Optional[str] = None
    
    # LLM Configuration
    openai_api_key: Optional[str] = None
    vllm_endpoint: str = "http://localhost:8000/v1"
    
    # Policy Configuration
    default_ttl_hours: int = 24
    enable_pii_redaction: bool = True
    policy_rules_path: str = "backend/policy/rules.json"
    
    # Security
    secret_key: str = "dev-secret-key-CHANGE-IN-PRODUCTION"
    allowed_origins: str = "http://localhost:3000,http://localhost:8080"
    
    @property
    def allowed_origins_list(self) -> list[str]:
        """Parse allowed_origins string into list."""
        return [origin.strip() for origin in self.allowed_origins.split(",")]
    
    # Application
    app_name: str = "SentinelCore"
    debug: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
