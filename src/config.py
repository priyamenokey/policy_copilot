"""Configuration management for Policy & Incident Copilot."""

import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Configuration
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    
    # Mode Configuration
    default_mode: str = "single"  # 'single' or 'multi'
    complexity_threshold: int = 500  # Character count threshold for multi-agent
    
    # Safety & Guardrails
    enable_prompt_injection_check: bool = True
    enable_pii_detection: bool = True
    enable_disallowed_advice_check: bool = True
    pii_redaction_enabled: bool = True
    
    # Logging Configuration
    log_level: str = "INFO"
    log_file: Optional[str] = "logs/copilot.log"
    enable_trace_id: bool = True
    
    # Agent Configuration
    max_agent_steps: int = 10
    agent_timeout_seconds: int = 300
    retries_on_failure: int = 2
    
    # Retrieval Configuration
    policy_db_path: str = "data/policies"
    max_context_length: int = 4096
    similarity_threshold: float = 0.7
    
    # Model Configuration
    model_name: str = "claude-3-5-sonnet-20241022"
    temperature: float = 0.3
    max_tokens: int = 2048
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
