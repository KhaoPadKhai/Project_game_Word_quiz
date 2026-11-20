from fastapi import APIRouter
from app.api.routes import auth, login, reset_password

router = APIRouter()
router.include_router(auth.router)
router.include_router(login.router)
router.include_router(reset_password.router)