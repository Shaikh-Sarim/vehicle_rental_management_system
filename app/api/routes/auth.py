from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.config import get_settings
from app.core.security import create_access_token
from app.database.session import get_db
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.auth_service import AuthenticationService


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)):
    service = AuthenticationService(UserRepository(db))
    user = service.authenticate(payload.email, payload.password)
    token = create_access_token(subject=str(user.id), role=user.role.value)

    settings = get_settings()
    response.set_cookie(
        key="vrms_access",
        value=token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=60 * 60,
    )
    return TokenResponse(access_token=token)


@router.get("/me")
def get_profile(current_user=Depends(get_current_user)):
    return {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "role": current_user.role.value,
        "is_active": current_user.is_active,
        "customer_id": current_user.customer.id if current_user.customer else None,
    }


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("vrms_access")
    return {"message": "Logged out successfully."}
