"""Servicio de autenticación y autorización."""

from __future__ import annotations

from src.application.dtos import AuthUserDTO, TokenResponseDTO, UserCreateDTO, UserLoginDTO
from src.domain.entities import User
from src.domain.exceptions import AuthenticationError, AuthorizationError
from src.domain.repositories import IUserRepository
from src.infrastructure.security.jwt_service import JWTService
from src.infrastructure.security.password_service import PasswordService


class AuthService:
    """Orquesta registro, login y validación de roles."""

    def __init__(self, user_repository: IUserRepository, jwt_service: JWTService, password_service: PasswordService) -> None:
        self.user_repository = user_repository
        self.jwt_service = jwt_service
        self.password_service = password_service

    def register(self, request: UserCreateDTO) -> AuthUserDTO:
        if self.user_repository.get_by_username(request.username):
            raise AuthenticationError("Username already exists")
        if self.user_repository.get_by_email(request.email):
            raise AuthenticationError("Email already exists")

        user = User(
            id=None,
            username=request.username,
            email=request.email,
            password_hash=self.password_service.hash_password(request.password),
            role=request.role,
        )
        saved_user = self.user_repository.save(user)
        return AuthUserDTO(id=saved_user.id, username=saved_user.username, email=saved_user.email, role=saved_user.role)

    def login(self, request: UserLoginDTO) -> TokenResponseDTO:
        user = self.user_repository.get_by_username(request.username)
        if user is None or not self.password_service.verify_password(request.password, user.password_hash):
            raise AuthenticationError("Invalid username or password")
        token = self.jwt_service.create_token(subject=str(user.id), role=user.role)
        return TokenResponseDTO(access_token=token)

    def decode_user(self, token: str) -> User:
        payload = self.jwt_service.decode_token(token)
        user_id = int(payload["sub"])
        user = self.user_repository.get_by_id(user_id)
        if user is None:
            raise AuthenticationError("User not found")
        return user

    def require_role(self, user: User, roles: set[str]) -> None:
        if user.role not in roles:
            raise AuthorizationError()
