from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProductReadDTO(BaseModel):
    """DTO de salida para productos."""

    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    name: str
    brand: str
    category: str
    size: int
    color: str
    price: float
    stock: int
    is_available: bool
    description: str = ""


class ProductListResponseDTO(BaseModel):
    """DTO de respuesta para listados de productos."""

    items: list[ProductReadDTO]
    total: int


class ProductSaleRequestDTO(BaseModel):
    """DTO de entrada para ventas de productos."""

    quantity: int = Field(default=1, ge=1)


class ChatRequestDTO(BaseModel):
    """DTO de entrada para mensajes del chat."""

    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)

    @field_validator("session_id", "message")
    @classmethod
    def not_empty(cls, value: str) -> str:
        """Evita cadenas vacías o con espacios."""
        if not value.strip():
            raise ValueError("Field cannot be empty")
        return value


class ChatResponseDTO(BaseModel):
    """DTO de salida para la respuesta del chat."""

    session_id: str
    user_message: str
    assistant_message: str
    timestamp: datetime


class ChatHistoryDTO(BaseModel):
    """DTO para representar mensajes almacenados en el historial."""

    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    role: str
    message: str
    timestamp: datetime


class ProductDTO(BaseModel):
    """DTO alternativo para compatibilidad con el taller."""

    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    name: str
    brand: str
    category: str
    size: int
    color: str
    price: float
    stock: int
    description: str = ""


class UserCreateDTO(BaseModel):
    """DTO para registrar usuarios."""

    username: str = Field(min_length=3)
    email: str = Field(min_length=5)
    password: str = Field(min_length=6)
    role: str = Field(default="customer")


class UserLoginDTO(BaseModel):
    """DTO para iniciar sesión."""

    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class TokenResponseDTO(BaseModel):
    """DTO para retornar el token JWT."""

    access_token: str
    token_type: str = "bearer"


class AuthUserDTO(BaseModel):
    """DTO público para exponer usuarios autenticados."""

    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    username: str
    email: str
    role: str


class CartItemDTO(BaseModel):
    """DTO de un elemento del carrito."""

    product_id: int
    quantity: int = Field(ge=1)


class CartResponseDTO(BaseModel):
    """DTO que representa el carrito completo."""

    user_id: int
    items: list[CartItemDTO]


class OrderItemDTO(BaseModel):
    """DTO de detalle de una orden."""

    product_id: int
    quantity: int
    unit_price: float


class OrderCreateDTO(BaseModel):
    """DTO para crear una orden desde el carrito."""

    shipping_email: str | None = None


class OrderResponseDTO(BaseModel):
    """DTO para retornar información de una orden."""

    id: int | None = None
    user_id: int
    items: list[OrderItemDTO]
    total_amount: float
    payment_status: str
    status: str


class OrderListResponseDTO(BaseModel):
    """DTO para retornar una lista de órdenes."""

    items: list[OrderResponseDTO]


class MessageResponseDTO(BaseModel):
    """DTO genérico para mensajes de respuesta."""

    detail: str


ChatMessageRequestDTO = ChatRequestDTO
ChatMessageResponseDTO = ChatResponseDTO
