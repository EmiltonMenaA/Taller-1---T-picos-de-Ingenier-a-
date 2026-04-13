from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from src.domain.exceptions import InsufficientStockError, InvalidProductDataError


@dataclass(slots=True)
class Product:
    """Entidad de dominio que representa un producto del e-commerce."""

    id: int | None
    name: str
    brand: str
    category: str
    size: int
    color: str
    price: float
    stock: int
    description: str = ""

    def __post_init__(self) -> None:
        """Valida las invariantes del producto al crear la entidad."""
        if not self.name.strip():
            raise InvalidProductDataError("Product name cannot be empty")
        if self.price <= 0:
            raise InvalidProductDataError("Product price must be greater than 0")
        if self.stock < 0:
            raise InvalidProductDataError("Product stock cannot be negative")

    @property
    def is_available(self) -> bool:
        """Indica si el producto tiene stock disponible."""
        return self.stock > 0

    def reduce_stock(self, quantity: int) -> None:
        """Reduce el stock disponible validando cantidad y disponibilidad."""
        if quantity <= 0:
            raise InvalidProductDataError("Quantity must be greater than 0")
        if self.stock < quantity:
            raise InsufficientStockError("Not enough stock to complete the sale")
        self.stock -= quantity

    def increase_stock(self, quantity: int) -> None:
        """Aumenta el stock disponible del producto."""
        if quantity <= 0:
            raise InvalidProductDataError("Quantity must be greater than 0")
        self.stock += quantity

    def sell(self, quantity: int = 1) -> None:
        """Alias de reduce_stock para compatibilidad con el flujo actual."""
        self.reduce_stock(quantity)


@dataclass(slots=True)
class User:
    """Entidad de dominio que representa un usuario autenticado del sistema."""

    id: int | None
    username: str
    email: str
    password_hash: str
    role: str = "customer"


@dataclass(slots=True)
class CartItem:
    """Elemento individual dentro del carrito de compras."""

    product_id: int
    quantity: int


@dataclass(slots=True)
class Cart:
    """Carrito de compras asociado a un usuario."""

    user_id: int
    items: list[CartItem] = field(default_factory=list)

    def add_item(self, product_id: int, quantity: int) -> None:
        """Agrega o incrementa un producto en el carrito."""
        existing_item = next((item for item in self.items if item.product_id == product_id), None)
        if existing_item:
            existing_item.quantity += quantity
            return
        self.items.append(CartItem(product_id=product_id, quantity=quantity))

    def remove_item(self, product_id: int) -> None:
        """Elimina un producto del carrito."""
        self.items = [item for item in self.items if item.product_id != product_id]

    def clear(self) -> None:
        """Vacía el carrito por completo."""
        self.items.clear()


@dataclass(slots=True)
class OrderItem:
    """Detalle de un producto dentro de una orden."""

    product_id: int
    quantity: int
    unit_price: float


@dataclass(slots=True)
class Order:
    """Entidad de dominio que representa una orden de compra."""

    id: int | None
    user_id: int
    items: list[OrderItem]
    total_amount: float
    payment_status: str = "pending"
    status: str = "created"


@dataclass(slots=True, kw_only=True)
class ChatMessage:
    """Entidad de dominio que representa un mensaje de conversación."""

    id: int | None = None
    session_id: str
    role: str
    message: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        """Valida los campos esenciales del mensaje de chat."""
        if not self.session_id.strip():
            raise InvalidProductDataError("Session id cannot be empty")
        if self.role not in {"user", "assistant"}:
            raise InvalidProductDataError("Role must be 'user' or 'assistant'")
        if not self.message.strip():
            raise InvalidProductDataError("Chat message cannot be empty")

    def is_from_user(self) -> bool:
        """Indica si el mensaje pertenece al usuario."""
        return self.role == "user"

    def is_from_assistant(self) -> bool:
        """Indica si el mensaje pertenece al asistente."""
        return self.role == "assistant"


@dataclass(slots=True, kw_only=True)
class ChatContext:
    """Value object que agrupa los mensajes recientes de una sesión."""

    max_messages: int = 6
    session_id: str
    messages: list[ChatMessage] = field(default_factory=list)

    def add_message(self, message: ChatMessage) -> None:
        """Agrega un mensaje al contexto conversacional."""
        self.messages.append(message)

    def last_messages(self, limit: int = 6) -> list[ChatMessage]:
        """Retorna los últimos mensajes manteniendo compatibilidad con el código previo."""
        return self.messages[-limit:]

    def get_recent_messages(self) -> list[ChatMessage]:
        """Retorna los últimos mensajes usando el límite configurado."""
        return self.messages[-self.max_messages:]

    def format_for_prompt(self, limit: int = 6) -> str:
        """Formatea el historial reciente para incluirlo en el prompt de IA."""
        messages = self.last_messages(limit)
        if not messages:
            return "No previous conversation."
        role_labels = {"user": "Usuario", "assistant": "Asistente"}
        return "\n".join(f"{role_labels.get(message.role, message.role)}: {message.message}" for message in messages)
