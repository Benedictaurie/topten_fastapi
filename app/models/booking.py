# models/booking.py
from sqlalchemy import Column, Integer, String, Date, DECIMAL, TIMESTAMP, Enum, ForeignKey
from datetime import datetime
from app.core.database import Base

class Booking(Base):
    __tablename__ = "booking"  
    
    booking_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    booking_code = Column(String(50), unique=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)  
    
    # Package reference fields
    package_id = Column(Integer, nullable=False)  # ID dari tabel tour/activity/rental
    package_type = Column(
        Enum('tour', 'activity', 'rental', name='package_type_enum'),
        nullable=False
    )
    
    # Booking details
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    num_persons = Column(Integer, default=1, nullable=False)
    status = Column(
        Enum('pending', 'confirmed', 'cancelled', 'completed', name='booking_status_enum'),
        default='pending',
        nullable=False
    )
    total_price = Column(Integer, nullable=False)
    
    # Timestamps
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(TIMESTAMP, nullable=True)