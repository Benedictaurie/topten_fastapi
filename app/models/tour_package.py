from sqlalchemy import Column, Integer, String, Text, DECIMAL, TIMESTAMP, Boolean
from datetime import datetime
from app.core.database import Base

class TourPackage(Base):
    __tablename__ = "tour_packages"
    
    tour_packages_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    price = Column(Integer, nullable=False) 
    duration_days = Column(Integer)
    is_available = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(TIMESTAMP, nullable=True)