from fastapi import APIRouter

from app.api.routes import auth, health, ingest, scholarships, students


api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(students.router)
api_router.include_router(scholarships.router)
api_router.include_router(ingest.router)
