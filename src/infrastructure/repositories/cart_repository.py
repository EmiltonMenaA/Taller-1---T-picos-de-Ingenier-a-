"""Repositorio SQLAlchemy para el carrito de compras."""

from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from src.domain.entities import Cart, CartItem
from src.infrastructure.db.models import CartItemModel


class SQLAlchemyCartRepository:
    """Repositorio para persistir el carrito por usuario."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_user_id(self, user_id: int) -> Cart:
        rows = self.session.execute(select(CartItemModel).where(CartItemModel.user_id == user_id)).scalars().all()
        items = [CartItem(product_id=row.product_id, quantity=row.quantity) for row in rows]
        return Cart(user_id=user_id, items=items)

    def save(self, cart: Cart) -> Cart:
        self.clear(cart.user_id)
        for item in cart.items:
            self.session.add(CartItemModel(user_id=cart.user_id, product_id=item.product_id, quantity=item.quantity))
        self.session.commit()
        return self.get_by_user_id(cart.user_id)

    def clear(self, user_id: int) -> None:
        self.session.execute(delete(CartItemModel).where(CartItemModel.user_id == user_id))
        self.session.commit()
