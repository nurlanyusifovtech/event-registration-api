from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, field_validator


class EventCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    date: datetime
    capacity: int = Field(..., gt=0)

    @field_validator("name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Tədbirin adı boş ola bilməz.")
        return cleaned


class EventResponse(BaseModel):
    id: int
    name: str
    date: datetime
    capacity: int

    model_config = {"from_attributes": True}


class EventDetailResponse(BaseModel):
    id: int
    name: str
    date: datetime
    capacity: int
    registered_count: int
    available_spots: int


class RegistrationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    email: EmailStr

    @field_validator("name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Şəxsin adı boş ola bilməz.")
        return cleaned

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()


class RegistrationResponse(BaseModel):
    id: int
    event_id: int
    name: str
    email: str
    created_at: datetime

    model_config = {"from_attributes": True}