from src.application.auth_service import AuthService
from src.application.dtos import UserCreateDTO, UserLoginDTO
from src.domain.entities import User
from src.infrastructure.security.jwt_service import JWTService
from src.infrastructure.security.password_service import PasswordService


class FakeUserRepository:
    def __init__(self) -> None:
        self.users: dict[int, User] = {}
        self.next_id = 1

    def get_by_id(self, user_id: int) -> User | None:
        return self.users.get(user_id)

    def get_by_username(self, username: str) -> User | None:
        return next((user for user in self.users.values() if user.username == username), None)

    def get_by_email(self, email: str) -> User | None:
        return next((user for user in self.users.values() if user.email == email), None)

    def save(self, user: User) -> User:
        if user.id is None:
            user.id = self.next_id
            self.next_id += 1
        self.users[user.id] = user
        return user


def test_register_and_login_user() -> None:
    repository = FakeUserRepository()
    service = AuthService(repository, JWTService("secret"), PasswordService())

    created_user = service.register(UserCreateDTO(username="jdoe", email="jdoe@example.com", password="secret123", role="customer"))
    assert created_user.username == "jdoe"
    assert created_user.role == "customer"

    token_response = service.login(UserLoginDTO(username="jdoe", password="secret123"))
    payload = JWTService("secret").decode_token(token_response.access_token)
    assert payload["role"] == "customer"
    assert payload["sub"] == str(created_user.id)
