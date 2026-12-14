from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Depends

from app.api.dependencies import get_current_user, require_roles
from app.models.enums import UserRole


router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="auth/login.html")


@router.get("/signup", response_class=HTMLResponse)
def signup_page(request: Request):
    return templates.TemplateResponse(request=request, name="auth/signup.html")


@router.get("/admin/dashboard", response_class=HTMLResponse, dependencies=[Depends(require_roles(UserRole.ADMIN))])
def admin_dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="dashboard/admin.html")


@router.get("/staff/dashboard", response_class=HTMLResponse, dependencies=[Depends(require_roles(UserRole.STAFF))])
def staff_dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="dashboard/staff.html")


@router.get("/customer/dashboard", response_class=HTMLResponse, dependencies=[Depends(require_roles(UserRole.CUSTOMER))])
def customer_dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="dashboard/customer.html")


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(request: Request, current_user=Depends(get_current_user)):
    dashboard_name = {
        "admin": "dashboard/admin.html",
        "staff": "dashboard/staff.html",
        "customer": "dashboard/customer.html",
    }.get(current_user.role.value, "dashboard/customer.html")
    return templates.TemplateResponse(request=request, name=dashboard_name)


@router.get("/vehicles", response_class=HTMLResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF, UserRole.CUSTOMER))])
def vehicles_page(request: Request):
    return templates.TemplateResponse(request=request, name="vehicles/index.html")


@router.get("/vehicles/{vehicle_id}", response_class=HTMLResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF, UserRole.CUSTOMER))])
def vehicle_detail_page(request: Request, vehicle_id: int):
    return templates.TemplateResponse(
        request=request,
        name="vehicles/detail.html",
        context={"vehicle_id": vehicle_id},
    )


@router.get("/bookings", response_class=HTMLResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF, UserRole.CUSTOMER))])
def bookings_page(request: Request):
    return templates.TemplateResponse(request=request, name="bookings/index.html")


@router.get("/customers", response_class=HTMLResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def customers_page(request: Request):
    return templates.TemplateResponse(request=request, name="customers/index.html")


@router.get("/maintenance", response_class=HTMLResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def maintenance_page(request: Request):
    return templates.TemplateResponse(request=request, name="maintenance/index.html")


@router.get("/payments", response_class=HTMLResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF, UserRole.CUSTOMER))])
def payments_page(request: Request):
    return templates.TemplateResponse(request=request, name="payments/index.html")


@router.get("/reports", response_class=HTMLResponse, dependencies=[Depends(require_roles(UserRole.ADMIN))])
def reports_page(request: Request):
    return templates.TemplateResponse(request=request, name="reports/index.html")
