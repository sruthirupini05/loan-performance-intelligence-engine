import os

# 1. backend/requirements.txt
with open("backend/requirements.txt", "w", encoding="utf-8") as f:
    f.write("""fastapi>=0.110.0
uvicorn[standard]>=0.27.0
pydantic>=2.7.0
pydantic-settings>=2.2.0
sqlalchemy>=2.0.30
pandas>=2.2.0
numpy>=1.26.0
scikit-learn>=1.4.0
xgboost>=2.0.0
shap>=0.45.0
scipy>=1.13.0
pyarrow>=16.0.0
python-dotenv>=1.0.0
structlog>=24.1.0
joblib>=1.4.0
matplotlib>=3.8.0
pytest>=8.2.0
pytest-asyncio>=0.23.0
httpx>=0.27.0
""")

# 2. backend/app/__init__.py
open("backend/app/__init__.py", "w").close()
open("backend/app/core/__init__.py", "w").close()
open("backend/app/models/__init__.py", "w").close()
open("backend/app/schemas/__init__.py", "w").close()
open("backend/app/services/__init__.py", "w").close()
open("backend/app/ml/__init__.py", "w").close()
open("backend/app/pipelines/__init__.py", "w").close()
open("backend/app/anomaly/__init__.py", "w").close()
open("backend/app/explainability/__init__.py", "w").close()
open("backend/app/scenarios/__init__.py", "w").close()
open("backend/app/reviewer/__init__.py", "w").close()
open("backend/app/api/__init__.py", "w").close()

# 3. backend/app/core/config.py
with open("backend/app/core/config.py", "w", encoding="utf-8") as f:
    f.write('''import os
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
''')

# 4. backend/app/core/database.py
with open("backend/app/core/database.py", "w", encoding="utf-8") as f:
    f.write('''from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from backend.app.core.config import settings

# SQLite / PostgreSQL standard sync engine
connect_args = {"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
engine = create_engine(settings.DATABASE_URL, connect_args=connect_args, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    Base.metadata.create_all(bind=engine)
''')

# 5. backend/app/core/logging_config.py
with open("backend/app/core/logging_config.py", "w", encoding="utf-8") as f:
    f.write('''import logging
import sys

def setup_logging():
    logger = logging.getLogger("lpie")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger

logger = setup_logging()
''')

print("Core files generated successfully")
