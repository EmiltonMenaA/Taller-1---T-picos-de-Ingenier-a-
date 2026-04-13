"""Excepciones específicas del dominio."""


class DomainError(Exception):
    """Clase base para errores del dominio."""


class InvalidProductDataError(DomainError):
    """Se lanza cuando los datos de un producto o mensaje son inválidos."""

    def __init__(self, message: str = "Datos de producto inválidos") -> None:
        super().__init__(message)


class ProductNotFoundError(DomainError):
    """Se lanza cuando un producto solicitado no existe."""

    def __init__(self, product_id: int | None = None) -> None:
        message = "Producto no encontrado" if product_id is None else f"Producto con ID {product_id} no encontrado"
        super().__init__(message)


class InsufficientStockError(DomainError):
    """Se lanza cuando no hay stock suficiente para completar una venta."""

    def __init__(self, message: str = "Stock insuficiente") -> None:
        super().__init__(message)


class ChatServiceError(DomainError):
    """Se lanza cuando ocurre un error al procesar el chat."""

    def __init__(self, message: str = "Error en el servicio de chat") -> None:
        super().__init__(message)


class AuthenticationError(DomainError):
    """Se lanza cuando la autenticación falla."""

    def __init__(self, message: str = "Autenticación inválida") -> None:
        super().__init__(message)


class AuthorizationError(DomainError):
    """Se lanza cuando un usuario no tiene permisos suficientes."""

    def __init__(self, message: str = "No tiene permisos para realizar esta acción") -> None:
        super().__init__(message)


class CartError(DomainError):
    """Se lanza cuando ocurre un error al manipular el carrito."""

    def __init__(self, message: str = "Error en el carrito de compras") -> None:
        super().__init__(message)


class OrderError(DomainError):
    """Se lanza cuando ocurre un error al crear o consultar órdenes."""

    def __init__(self, message: str = "Error en el sistema de órdenes") -> None:
        super().__init__(message)


class PaymentError(DomainError):
    """Se lanza cuando el pago no puede procesarse."""

    def __init__(self, message: str = "Error al procesar el pago") -> None:
        super().__init__(message)
