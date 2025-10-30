import os
from sqlalchemy import create_engine, Column, String, Float, Integer, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Database connection - use SQLite for development if PostgreSQL not available
USE_SQLITE = os.getenv("USE_SQLITE", "false").lower() == "true"

if USE_SQLITE:
    DATABASE_URL = "sqlite:///./airiskguard.db"
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    # PostgreSQL connection - using psycopg3
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        f"postgresql+psycopg://{os.getenv('POSTGRES_USER', 'postgres')}:{os.getenv('POSTGRES_PASSWORD', 'postgres')}@{os.getenv('POSTGRES_HOST', 'localhost')}:{os.getenv('POSTGRES_PORT', '5432')}/{os.getenv('POSTGRES_DB', 'airiskguard')}"
    )
    try:
        engine = create_engine(DATABASE_URL)
        # Test connection
        with engine.connect() as conn:
            from sqlalchemy import text
            conn.execute(text("SELECT 1"))
    except Exception:
        # Fallback to SQLite if PostgreSQL not available
        print("PostgreSQL not available, falling back to SQLite...")
        DATABASE_URL = "sqlite:///./airiskguard.db"
        engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Database Models
class RiskScore(Base):
    __tablename__ = "risk_scores"
    
    risk_id = Column(String, primary_key=True)
    entity_id = Column(String, index=True)
    entity_type = Column(String)
    risk_score = Column(Float)
    risk_level = Column(String)
    confidence = Column(Float)
    factors = Column(Text)  # JSON string
    timestamp = Column(DateTime)
    created_at = Column(DateTime)


class AnomalyDetection(Base):
    __tablename__ = "anomaly_detections"
    
    anomaly_id = Column(String, primary_key=True)
    transaction_id = Column(String, index=True)
    entity_id = Column(String, index=True)
    is_anomaly = Column(Boolean)
    anomaly_score = Column(Float)
    anomaly_type = Column(String)
    explanation = Column(Text)
    timestamp = Column(DateTime)
    created_at = Column(DateTime)


class Insight(Base):
    __tablename__ = "insights"
    
    insight_id = Column(String, primary_key=True)
    risk_id = Column(String, index=True)
    entity_id = Column(String, index=True)
    explanation = Column(Text)
    key_findings = Column(Text)  # JSON string
    recommendations = Column(Text)  # JSON string
    confidence = Column(Float)
    generated_at = Column(DateTime)
    created_at = Column(DateTime)


class Feedback(Base):
    __tablename__ = "feedback"
    
    feedback_id = Column(String, primary_key=True)
    risk_id = Column(String, index=True)
    entity_id = Column(String, index=True)
    predicted_risk_score = Column(Float)
    actual_outcome = Column(String)
    corrected_risk_score = Column(Float)
    auditor_notes = Column(Text)
    timestamp = Column(DateTime)
    created_at = Column(DateTime)


class Transaction(Base):
    __tablename__ = "transactions"
    
    transaction_id = Column(String, primary_key=True)
    account_id = Column(String, index=True)
    merchant_id = Column(String, index=True)
    amount = Column(Float)
    category = Column(String)
    location = Column(String)
    device_id = Column(String)
    timestamp = Column(DateTime)
    created_at = Column(DateTime)


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables"""
    try:
        Base.metadata.create_all(bind=engine)
        print("Database initialized successfully!")
    except Exception as e:
        print(f"Warning: Database initialization failed: {e}")
        print("App will continue but database features may not work.")

