# app
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, example="John Doe")
    email: EmailStr = Field(..., example="john@example.com")


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, example="password123")


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255, example="John Doe Updated")
    email: Optional[EmailStr] = Field(None, example="john.updated@example.com")
    password: Optional[str] = Field(None, min_length=6, example="newpassword123")


class UserRead(UserBase):
    id_users: int
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # Mengganti orm_mode untuk Pydantic v2