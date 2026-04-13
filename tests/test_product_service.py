import pytest

from src.application.product_service import ProductService
from src.domain.entities import Product
from src.domain.exceptions import InsufficientStockError, ProductNotFoundError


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


@pytest.fixture()
def service() -> ProductService:
    products = [
        Product(id=1, name="Air Zoom Pegasus", brand="Nike", category="Running", size=42, color="Negro", price=120.0, stock=5),
        Product(id=2, name="Suede Classic", brand="Puma", category="Casual", size=40, color="Azul", price=80.0, stock=0),
    ]
    return ProductService(FakeProductRepository(products))


def test_list_products_filters_by_brand_and_availability(service: ProductService) -> None:
    items = service.list_products(brand="Nike", available=True)
    assert len(items) == 1
    assert items[0].brand == "Nike"
    assert items[0].is_available is True


def test_sell_product_reduces_stock(service: ProductService) -> None:
    result = service.sell_product(1, quantity=2)
    assert result.stock == 3
    assert result.is_available is True


def test_sell_product_raises_when_stock_is_insufficient(service: ProductService) -> None:
    with pytest.raises(InsufficientStockError):
        service.sell_product(1, quantity=10)


def test_get_product_raises_when_missing(service: ProductService) -> None:
    with pytest.raises(ProductNotFoundError):
        service.get_product(999)
