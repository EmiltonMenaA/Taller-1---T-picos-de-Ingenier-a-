"""Repositorio SQLAlchemy para usuarios."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.domain.entities import User
from src.infrastructure.db.models import UserModel


class SQLAlchemyUserRepository:
    """Repositorio para persistir y consultar usuarios."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, user_id: int) -> User | None:
        model = self.session.get(UserModel, user_id)
        return self._to_entity(model) if model else None

    def get_by_username(self, username: str) -> User | None:
        model = self.session.execute(select(UserModel).where(UserModel.username == username)).scalar_one_or_none()
        return self._to_entity(model) if model else None

    def get_by_email(self, email: str) -> User | None:
        model = self.session.execute(select(UserModel).where(UserModel.email == email)).scalar_one_or_none()
        return self._to_entity(model) if model else None

    def save(self, user: User) -> User:
        if user.id is None:
            model = UserModel(username=user.username, email=user.email, password_hash=user.password_hash, role=user.role)
            self.session.add(model)
            self.session.commit()
            self.session.refresh(model)
            return self._to_entity(model)

        model = self.session.get(UserModel, user.id)
        if model is None:
            raise ValueError(f"User with id {user.id} does not exist")

        model.username = user.username
        model.email = user.email
        model.password_hash = user.password_hash
        model.role = user.role
        self.session.commit()
        self.session.refresh(model)
        return self._to_entity(model)

    @staticmethod
    def _to_entity(model: UserModel) -> User:
        return User(id=model.id, username=model.username, email=model.email, password_hash=model.password_hash, role=model.role)
