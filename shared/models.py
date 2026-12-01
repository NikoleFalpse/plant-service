from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ─── Plant ───
class PlantStatus(str, Enum):
    HEALTHY = "healthy"
    DISEASED = "diseased"
    UNKNOWN = "unknown"


class PlantCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    species: Optional[str] = None
    photo_url: Optional[str] = None


class PlantResponse(BaseModel):
    id: str
    name: str
    species: Optional[str] = None
    photo_url: Optional[str] = None
    status: PlantStatus = PlantStatus.UNKNOWN
    created_at: datetime = Field(default_factory=datetime.utcnow)


class PlantUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    species: Optional[str] = None
    status: Optional[PlantStatus] = None


# ─── Vision / Diagnosis ───
class DiagnosisRequest(BaseModel):
    plant_id: str
    photo_url: str


class DiagnosisResult(BaseModel):
    plant_id: str
    disease: Optional[str] = None
    confidence: float = Field(..., ge=0.0, le=1.0)
    recommendations: List[str] = []
    diagnosed_at: datetime = Field(default_factory=datetime.utcnow)


# ─── Care Plan ───
class CarePlanCreate(BaseModel):
    plant_id: str
    disease: Optional[str] = None


class CarePlanResponse(BaseModel):
    id: str
    plant_id: str
    watering_schedule: str
    fertilizing_schedule: str
    light_requirements: str
    special_instructions: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ─── Notification ───
class NotificationCreate(BaseModel):
    user_id: str
    title: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1, max_length=1000)
    type: str = "info"


class NotificationResponse(BaseModel):
    id: str
    user_id: str
    title: str
    message: str
    type: str
    is_read: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ─── Reminder ───
class ReminderCreate(BaseModel):
    plant_id: str
    user_id: str
    action: str = Field(..., min_length=1, max_length=200)
    scheduled_at: datetime


class ReminderResponse(BaseModel):
    id: str
    plant_id: str
    user_id: str
    action: str
    scheduled_at: datetime
    is_triggered: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ─── Auth ───
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"