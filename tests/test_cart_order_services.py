from src.application.cart_service import CartService
from src.application.order_service import OrderService
from src.domain.entities import Cart, CartItem, Order, OrderItem, Product, User
from src.infrastructure.notifications.email_service import LoggingEmailSender
from src.infrastructure.payments.payment_service import LocalPaymentGateway


class FakeProductRepository:
    def __init__(self, products: list[Product]) -> None:
        self.products = {product.id: product for product in products if product.id is not None}

    def list_all(self) -> list[Product]:
        return list(self.products.values())

    def get_by_id(self, product_id: int) -> Product | None:
        return self.products.get(product_id)

    def save(self, product: Product) -> Product:
        assert product.id is not None
        self.products[product.id] = product
        return product

    def list_available(self) -> list[Product]:
        return [product for product in self.products.values() if product.is_available]

    def delete(self, product_id: int) -> bool:
        return self.products.pop(product_id, None) is not None

    def get_by_brand(self, brand: str) -> list[Product]:
        return [product for product in self.products.values() if brand.lower() in product.brand.lower()]

    def get_by_category(self, category: str) -> list[Product]:
        return [product for product in self.products.values() if category.lower() in product.category.lower()]


class FakeCartRepository:
    def __init__(self) -> None:
        self.carts: dict[int, Cart] = {}

    def get_by_user_id(self, user_id: int) -> Cart:
        return self.carts.get(user_id, Cart(user_id=user_id, items=[]))

    def save(self, cart: Cart) -> Cart:
        self.carts[cart.user_id] = cart
        return cart

    def clear(self, user_id: int) -> None:
        self.carts[user_id] = Cart(user_id=user_id, items=[])


class FakeOrderRepository:
    def __init__(self) -> None:
        self.orders: dict[int, Order] = {}
        self.next_id = 1

    def save(self, order: Order) -> Order:
        if order.id is None:
            order.id = self.next_id
            self.next_id += 1
        self.orders[order.id] = order
        return order

    def get_by_user_id(self, user_id: int) -> list[Order]:
        return [order for order in self.orders.values() if order.user_id == user_id]

    def get_by_id(self, order_id: int) -> Order | None:
        return self.orders.get(order_id)


class FakeUserRepository:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_by_id(self, user_id: int) -> User | None:
        return self.user if self.user.id == user_id else None

    def get_by_username(self, username: str) -> User | None:
        return None

    def get_by_email(self, email: str) -> User | None:
        return None

    def save(self, user: User) -> User:
        return user


def test_cart_service_adds_and_removes_items() -> None:
    product_repository = FakeProductRepository([Product(id=1, name="Air Zoom Pegasus", brand="Nike", category="Running", size=42, color="Negro", price=120.0, stock=5)])
    cart_service = CartService(FakeCartRepository(), product_repository)

    cart = cart_service.add_item(1, 1, 2)
    assert cart.items[0].quantity == 2

    cart = cart_service.remove_item(1, 1)
    assert cart.items == []


def test_checkout_creates_paid_order_and_clears_cart() -> None:
    product_repository = FakeProductRepository([Product(id=1, name="Air Zoom Pegasus", brand="Nike", category="Running", size=42, color="Negro", price=120.0, stock=5)])
    cart_repository = FakeCartRepository()
    cart_repository.save(Cart(user_id=1, items=[CartItem(product_id=1, quantity=2)]))
    order_repository = FakeOrderRepository()
    user_repository = FakeUserRepository(User(id=1, username="cliente", email="cliente@example.com", password_hash="hash", role="customer"))
    email_sender = LoggingEmailSender()
    service = OrderService(order_repository, cart_repository, product_repository, user_repository, LocalPaymentGateway(), email_sender)

    order = service.checkout(1, shipping_email="cliente@example.com")

    assert order.payment_status == "paid"
    assert order.status == "completed"
    assert product_repository.get_by_id(1).stock == 3
    assert cart_repository.get_by_user_id(1).items == []
    assert len(email_sender.sent_messages) == 1
