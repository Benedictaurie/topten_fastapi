from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ActivityPackageBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, example="White Water Rafting")
    description: Optional[str] = Field(None, example="Exciting white water rafting adventure")
    price_per_person: int = Field(..., gt=0, example=350000)
    is_available: bool = Field(default=True, example=True)


class ActivityPackageCreate(ActivityPackageBase):
    pass


class ActivityPackageUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255, example="White Water Rafting Updated")
    description: Optional[str] = Field(None, example="Updated description")
    price_per_person: Optional[int] = Field(None, gt=0, example=400000)
    is_available: Optional[bool] = Field(None, example=False)


class ActivityPackageRead(ActivityPackageBase):
    activity_package_id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True