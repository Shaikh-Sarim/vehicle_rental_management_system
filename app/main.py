from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.page_routes import router as page_router
from app.api.routes.auth import router as auth_router
from app.api.routes.vehicles import router as vehicle_router
from app.api.routes.customers import router as customer_router
from app.api.routes.employees import router as employee_router
from app.api.routes.bookings import router as booking_router
from app.api.routes.maintenance import router as maintenance_router
from app.api.routes.returns import router as return_router
from app.api.routes.payments import router as payment_router
from app.api.routes.reports import router as report_router
from app.api.routes.staff_tasks import router as staff_task_router
from app.core.config import get_settings


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    debug=settings.app_env == "development",
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(page_router)
app.include_router(auth_router)
app.include_router(vehicle_router, prefix="/api")
app.include_router(customer_router, prefix="/api")
app.include_router(employee_router, prefix="/api")
app.include_router(booking_router, prefix="/api")
app.include_router(maintenance_router, prefix="/api")
app.include_router(return_router, prefix="/api")
app.include_router(payment_router, prefix="/api")
app.include_router(report_router, prefix="/api")
app.include_router(staff_task_router, prefix="/api")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "healthy", "service": settings.app_name}
