
from fastapi import APIRouter
from .auth import router as auth_router
from .users import router as users_router
from .customers import router as customers_router
from .ledger import router as ledger_router
from .payments import router as payments_router
from .reminders import router as reminders_router
from .staff import router as staff_router
from .analytics import router as analytics_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["authentication"])
api_router.include_router(users_router, prefix="/users", tags=["users"])
api_router.include_router(customers_router, prefix="/customers", tags=["customers"])
api_router.include_router(ledger_router, prefix="/ledger", tags=["ledger"])
api_router.include_router(payments_router, prefix="/payments", tags=["payments"])
api_router.include_router(reminders_router, prefix="/reminders", tags=["reminders"])
api_router.include_router(staff_router, prefix="/staff", tags=["staff"])
api_router.include_router(analytics_router, prefix="/analytics", tags=["analytics"])

