from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./events.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class RawEvent(Base):
    """Stores raw incoming events before normalization"""
    __tablename__ = "raw_events"
    
    id = Column(Integer, primary_key=True, index=True)
    event_hash = Column(String, unique=True, index=True, nullable=False)
    source = Column(String, index=True)
    raw_payload = Column(Text, nullable=False)
    received_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    processed = Column(Boolean, default=False, index=True)
    processing_error = Column(Text, nullable=True)


class NormalizedEvent(Base):
    """Stores normalized events in canonical format"""
    __tablename__ = "normalized_events"
    
    id = Column(Integer, primary_key=True, index=True)
    event_hash = Column(String, unique=True, index=True, nullable=False)
    client_id = Column(String, index=True, nullable=False)
    metric = Column(String, nullable=True)
    amount = Column(Float, nullable=True)
    timestamp = Column(DateTime, index=True, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    raw_event_id = Column(Integer, nullable=True)


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

