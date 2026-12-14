from collections.abc import Iterable

from fastapi import HTTPException, status

from app.models.enums import UserRole


def require_role(user_role: UserRole, allowed_roles: Iterable[UserRole]) -> None:
    if user_role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to perform this operation.",
        )
