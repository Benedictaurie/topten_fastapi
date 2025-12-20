# models/activity_package.py
from sqlalchemy import Column, Integer, String, Text, DECIMAL, TIMESTAMP, Boolean
from datetime import datetime
from app.core.database import Base

class ActivityPackage(Base):
    __tablename__ = "activity_packages"
    
    activity_package_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    price_per_person = Column(Integer, nullable=False)
    is_available = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(TIMESTAMP, nullable=True)