"""Repositorio SQLAlchemy para órdenes."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.domain.entities import Order, OrderItem
from src.infrastructure.db.models import OrderItemModel, OrderModel


class SQLAlchemyOrderRepository:
    """Repositorio para persistir órdenes y sus detalles."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, order: Order) -> Order:
        if order.id is None:
            model = OrderModel(user_id=order.user_id, total_amount=order.total_amount, payment_status=order.payment_status, status=order.status)
            self.session.add(model)
            self.session.flush()
            for item in order.items:
                self.session.add(
                    OrderItemModel(
                        order_id=model.id,
                        product_id=item.product_id,
                        quantity=item.quantity,
                        unit_price=item.unit_price,
                    )
                )
            self.session.commit()
            self.session.refresh(model)
            return self.get_by_id(model.id) or order

        model = self.session.get(OrderModel, order.id)
        if model is None:
            raise ValueError(f"Order with id {order.id} does not exist")

        model.user_id = order.user_id
        model.total_amount = order.total_amount
        model.payment_status = order.payment_status
        model.status = order.status
        self.session.query(OrderItemModel).filter(OrderItemModel.order_id == order.id).delete()
        for item in order.items:
            self.session.add(
                OrderItemModel(
                    order_id=order.id,
                    product_id=item.product_id,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                )
            )
        self.session.commit()
        self.session.refresh(model)
        return self.get_by_id(model.id) or order

    def get_by_user_id(self, user_id: int) -> list[Order]:
        rows = self.session.execute(select(OrderModel).where(OrderModel.user_id == user_id).order_by(OrderModel.id.desc())).scalars().all()
        return [self._load_order(row) for row in rows]

    def get_by_id(self, order_id: int) -> Order | None:
        model = self.session.get(OrderModel, order_id)
        return self._load_order(model) if model else None

    def _load_order(self, model: OrderModel) -> Order:
        item_rows = self.session.execute(select(OrderItemModel).where(OrderItemModel.order_id == model.id)).scalars().all()
        items = [OrderItem(product_id=row.product_id, quantity=row.quantity, unit_price=float(row.unit_price)) for row in item_rows]
        return Order(id=model.id, user_id=model.user_id, items=items, total_amount=float(model.total_amount), payment_status=model.payment_status, status=model.status)
