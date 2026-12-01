from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.hotel import hotel_router
from app.api.v1.room import room_router, room_type_router
from app.api.v1.customer import customer_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(hotel_router)
api_router.include_router(customer_router)
api_router.include_router(room_type_router)
api_router.include_router(room_router)
