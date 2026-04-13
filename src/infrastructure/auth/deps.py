"""Dependencias de autenticación para FastAPI."""

from __future__ import annotations

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from src.application.auth_service import AuthService
from src.config import get_settings
from src.domain.entities import User
from src.domain.exceptions import AuthenticationError, AuthorizationError
from src.infrastructure.db.database import get_db
from src.infrastructure.repositories.user_repository import SQLAlchemyUserRepository
from src.infrastructure.security.jwt_service import JWTService
from src.infrastructure.security.password_service import PasswordService

bearer_scheme = HTTPBearer(auto_error=False)


def get_user_repository(session: Session = Depends(get_db)) -> SQLAlchemyUserRepository:
    return SQLAlchemyUserRepository(session)


def get_password_service() -> PasswordService:
    return PasswordService()


def get_jwt_service() -> JWTService:
    settings = get_settings()
    return JWTService(secret_key=settings.jwt_secret_key)


def get_auth_service(
    user_repository: SQLAlchemyUserRepository = Depends(get_user_repository),
    jwt_service: JWTService = Depends(get_jwt_service),
    password_service: PasswordService = Depends(get_password_service),
) -> AuthService:
    return AuthService(user_repository, jwt_service, password_service)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    auth_service: AuthService = Depends(get_auth_service),
) -> User:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")
    try:
        return auth_service.decode_user(credentials.credentials)
    except AuthenticationError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc


def require_role(*roles: str):
    def dependency(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
        return user

    return dependency
