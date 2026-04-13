from __future__ import annotations

from typing import Protocol

from src.domain.entities import Cart, ChatMessage, Order, Product, User


class IProductRepository(Protocol):
    """Contrato para acceso a productos sin acoplar el dominio a la base de datos."""

    def list_all(self) -> list[Product]:
        """Retorna todos los productos."""
        ...

    def get_by_id(self, product_id: int) -> Product | None:
        """Retorna un producto por ID o None si no existe."""
        ...

    def save(self, product: Product) -> Product:
        """Crea o actualiza un producto."""
        ...

    def list_available(self) -> list[Product]:
        """Retorna solo los productos con stock disponible."""
        ...

    def delete(self, product_id: int) -> bool:
        """Elimina un producto por ID y retorna True si existía."""
        ...

    def get_by_brand(self, brand: str) -> list[Product]:
        """Retorna productos filtrados por marca."""
        ...

    def get_by_category(self, category: str) -> list[Product]:
        """Retorna productos filtrados por categoría."""
        ...


class IUserRepository(Protocol):
    """Contrato para persistir y consultar usuarios."""

    def get_by_id(self, user_id: int) -> User | None:
        ...

    def get_by_username(self, username: str) -> User | None:
        ...

    def get_by_email(self, email: str) -> User | None:
        ...

    def save(self, user: User) -> User:
        ...


class ICartRepository(Protocol):
    """Contrato para persistir el carrito de compras."""

    def get_by_user_id(self, user_id: int) -> Cart:
        ...

    def save(self, cart: Cart) -> Cart:
        ...

    def clear(self, user_id: int) -> None:
        ...


class IOrderRepository(Protocol):
    """Contrato para persistir órdenes de compra."""

    def save(self, order: Order) -> Order:
        ...

    def get_by_user_id(self, user_id: int) -> list[Order]:
        ...

    def get_by_id(self, order_id: int) -> Order | None:
        ...


class IChatRepository(Protocol):
    """Contrato para persistir y consultar el historial de chat."""

    def get_session_history(self, session_id: str, limit: int = 6) -> list[ChatMessage]:
        """Retorna el historial cronológico de una sesión."""
        ...

    def save_messages(self, messages: list[ChatMessage]) -> None:
        """Guarda una colección de mensajes."""
        ...

    def save_message(self, message: ChatMessage) -> ChatMessage:
        """Guarda un único mensaje y retorna la entidad persistida."""
        ...

    def get_recent_messages(self, session_id: str, count: int) -> list[ChatMessage]:
        """Retorna los últimos N mensajes de una sesión."""
        ...

    def delete_session_history(self, session_id: str) -> int:
        """Elimina el historial de una sesión y retorna la cantidad borrada."""
        ...
