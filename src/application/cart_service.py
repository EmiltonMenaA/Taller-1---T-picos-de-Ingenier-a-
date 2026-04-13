"""Servicio de aplicación para el carrito de compras."""

from __future__ import annotations

from src.application.dtos import CartItemDTO, CartResponseDTO
from src.domain.entities import Cart
from src.domain.exceptions import CartError, InvalidProductDataError, ProductNotFoundError
from src.domain.repositories import ICartRepository, IProductRepository


class CartService:
    """Orquesta las operaciones del carrito."""

    def __init__(self, cart_repository: ICartRepository, product_repository: IProductRepository) -> None:
        self.cart_repository = cart_repository
        self.product_repository = product_repository

    def get_cart(self, user_id: int) -> CartResponseDTO:
        cart = self.cart_repository.get_by_user_id(user_id)
        return CartResponseDTO(user_id=user_id, items=[CartItemDTO(product_id=item.product_id, quantity=item.quantity) for item in cart.items])

    def add_item(self, user_id: int, product_id: int, quantity: int) -> CartResponseDTO:
        if quantity <= 0:
            raise InvalidProductDataError("Quantity must be greater than 0")
        if self.product_repository.get_by_id(product_id) is None:
            raise ProductNotFoundError(product_id)

        cart = self.cart_repository.get_by_user_id(user_id)
        cart.add_item(product_id, quantity)
        saved_cart = self.cart_repository.save(cart)
        return self.get_cart(saved_cart.user_id)

    def remove_item(self, user_id: int, product_id: int) -> CartResponseDTO:
        cart = self.cart_repository.get_by_user_id(user_id)
        cart.remove_item(product_id)
        self.cart_repository.save(cart)
        return self.get_cart(user_id)

    def clear_cart(self, user_id: int) -> None:
        self.cart_repository.clear(user_id)
