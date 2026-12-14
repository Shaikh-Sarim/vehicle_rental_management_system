import re

from fastapi import HTTPException, status

from app.core.security import verify_password
from app.repositories.user_repository import UserRepository


EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


class AuthenticationService:
    def __init__(self, users: UserRepository):
        self.users = users

    def authenticate(self, email: str, password: str):
        normalized_email = email.strip().lower()
        if not EMAIL_PATTERN.fullmatch(normalized_email):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid email address.")

        user = self.users.get_by_email(normalized_email)
        if user is None or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This account is inactive.")
        return user
