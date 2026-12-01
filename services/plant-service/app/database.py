from sqlalchemy import create_engine, Column, String, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID as PyUUID
import os
import uuid

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/plants_db")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class Plant(Base):
    __tablename__ = "plants"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    species = Column(String(200), nullable=True)
    photo_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class IdempotencyRecord(Base):
    __tablename__ = "idempotency_records"
    key = Column(String(255), primary_key=True)
    entity_id = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class PlantCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    species: Optional[str] = None
    photo_url: Optional[str] = None

class PlantResponse(BaseModel):
    id: PyUUID
    user_id: PyUUID
    name: str
    species: Optional[str]
    photo_url: Optional[str]
    created_at: datetime
    class Config:
        from_attributes = True

class PlantListResponse(BaseModel):
    items: List[PlantResponse]
    total: int
    page: int
    size: int