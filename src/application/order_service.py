"""Servicio de aplicación para checkout y órdenes."""

from __future__ import annotations

from src.application.dtos import OrderItemDTO, OrderResponseDTO
from src.domain.entities import Order, OrderItem
from src.domain.exceptions import OrderError, PaymentError, ProductNotFoundError
from src.domain.repositories import ICartRepository, IOrderRepository, IProductRepository, IUserRepository
from src.infrastructure.notifications.email_service import EmailSender
from src.infrastructure.payments.payment_service import PaymentGateway


class OrderService:
    """Orquesta el checkout del carrito, el pago y la notificación."""

    def __init__(
        self,
        order_repository: IOrderRepository,
        cart_repository: ICartRepository,
        product_repository: IProductRepository,
        user_repository: IUserRepository,
        payment_gateway: PaymentGateway,
        email_sender: EmailSender,
    ) -> None:
        self.order_repository = order_repository
        self.cart_repository = cart_repository
        self.product_repository = product_repository
        self.user_repository = user_repository
        self.payment_gateway = payment_gateway
        self.email_sender = email_sender

    def checkout(self, user_id: int, shipping_email: str | None = None) -> OrderResponseDTO:
        cart = self.cart_repository.get_by_user_id(user_id)
        if not cart.items:
            raise OrderError("Cart is empty")

        order_items: list[OrderItem] = []
        total_amount = 0.0
        for item in cart.items:
            product = self.product_repository.get_by_id(item.product_id)
            if product is None:
                raise ProductNotFoundError(item.product_id)
            product.reduce_stock(item.quantity)
            self.product_repository.save(product)
            order_item = OrderItem(product_id=product.id or item.product_id, quantity=item.quantity, unit_price=product.price)
            order_items.append(order_item)
            total_amount += item.quantity * product.price

        order = Order(id=None, user_id=user_id, items=order_items, total_amount=total_amount)
        saved_order = self.order_repository.save(order)
        payment_result = self.payment_gateway.charge(saved_order)
        if not payment_result.approved:
            raise PaymentError("Payment rejected")

        saved_order.payment_status = "paid"
        saved_order.status = "completed"
        saved_order = self.order_repository.save(saved_order)
        self.cart_repository.clear(user_id)

        user = self.user_repository.get_by_id(user_id)
        if user and shipping_email:
            self.email_sender.send(shipping_email, "Orden confirmada", f"Tu orden #{saved_order.id} fue confirmada por ${saved_order.total_amount:.2f}")

        return self._to_dto(saved_order)

    def get_orders(self, user_id: int) -> list[OrderResponseDTO]:
        return [self._to_dto(order) for order in self.order_repository.get_by_user_id(user_id)]

    def get_order(self, user_id: int, order_id: int) -> OrderResponseDTO:
        order = self.order_repository.get_by_id(order_id)
        if order is None or order.user_id != user_id:
            raise OrderError("Order not found")
        return self._to_dto(order)

    @staticmethod
    def _to_dto(order: Order) -> OrderResponseDTO:
        return OrderResponseDTO(
            id=order.id,
            user_id=order.user_id,
            items=[OrderItemDTO(product_id=item.product_id, quantity=item.quantity, unit_price=item.unit_price) for item in order.items],
            total_amount=order.total_amount,
            payment_status=order.payment_status,
            status=order.status,
        )
