from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Application settings using Pydantic BaseSettings."""
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')
    
    # LLM Settings (Groq specific)
    clarity_api_key: str = ""
    research_api_key: str = ""
    validator_api_key: str = ""
    synthesis_api_key: str = ""
    
    # Model config
    model_name: str = "llama-3.3-70b-versatile"
    temperature: float = 0.0
    
    # Tools
    tavily_api_key: Optional[str] = None
    
    # Graph Settings
    max_retries: int = 3
    
    # Observability
    log_level: str = "INFO"

config = Settings()

