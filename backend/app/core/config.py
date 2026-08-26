import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Loan Performance Intelligence Engine (LPIE)"
    APP_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    
    # Storage & Database
    DATABASE_URL: str = "sqlite:///./lpie.db"
    MODEL_REGISTRY_PATH: str = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../models/registry"))
    DATA_PATH: str = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../data"))
    DEMO_DATA_PATH: str = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../data/demo/demo_loans.csv"))
    
    # Financial Risk Thresholds (Configurable)
    RISK_THRESHOLD_LOW: float = 0.05      # < 5% PD = LOW
    RISK_THRESHOLD_MEDIUM: float = 0.15   # 5% - 15% PD = MEDIUM
    RISK_THRESHOLD_HIGH: float = 0.30     # 15% - 30% PD = HIGH, >= 30% = CRITICAL
    
    # LLM Assistant Layer (Optional, with deterministic fallback)
    LLM_PROVIDER: str = "gemini"  # or openai
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    
    # Anomaly Detection Settings
    ANOMALY_CONTAMINATION: float = 0.05
    
    class Config:
        env_file = ".env"
        extra = "allow"

settings = Settings()
