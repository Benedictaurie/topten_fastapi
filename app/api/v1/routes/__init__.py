# app/api/v1/routes/__init__.py
from .auth import router as auth_router
from .user import router as user_router
from .activities import router as activities_router
from .bookings import router as bookings_router
from .rentals import router as rentals_router
from .tours import router as tours_router

__all__ = [
    "auth_router",
    "user_router",
    "activities_router",
    "bookings_router", 
    "rentals_router",
    "tours_router"
]