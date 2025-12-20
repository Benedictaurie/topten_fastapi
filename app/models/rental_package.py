# models/rental_package.py
from sqlalchemy import Column, Integer, String, Text, DECIMAL, TIMESTAMP, Boolean
from datetime import datetime
from app.core.database import Base

class RentalPackage(Base):
    __tablename__ = "rental_packages"
    
    rental_packages_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    type = Column(String(100))  # mobil, motor, dll
    brand = Column(String(100))
    model = Column(String(100))
    plate_number = Column(String(20))
    description = Column(Text)
    price_per_day = Column(Integer, nullable=False)
    is_available = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(TIMESTAMP, nullable=True)