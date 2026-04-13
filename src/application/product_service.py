from src.application.dtos import ProductReadDTO
from src.domain.entities import Product
from src.domain.exceptions import ProductNotFoundError
from src.domain.repositories import IProductRepository
from src.infrastructure.cache.cache_service import RedisCacheService


class ProductService:
    """Servicio de aplicación para consultar y modificar productos."""

    def __init__(self, product_repository: IProductRepository, cache_service: RedisCacheService | None = None) -> None:
        """Inyecta el repositorio de productos y, opcionalmente, una caché."""
        self.product_repository = product_repository
        self.cache_service = cache_service

    def list_products(self, brand: str | None = None, category: str | None = None, available: bool | None = None) -> list[ProductReadDTO]:
        """Lista productos aplicando filtros opcionales."""
        cache_key = f"products:list:{brand}:{category}:{available}"
        if self.cache_service:
            cached_products = self.cache_service.get(cache_key)
            if isinstance(cached_products, list):
                return cached_products

        products = self.product_repository.list_all()
        if brand:
            products = [product for product in products if product.brand.lower() == brand.lower()]
        if category:
            products = [product for product in products if product.category.lower() == category.lower()]
        if available is True:
            products = [product for product in products if product.is_available]
        if available is False:
            products = [product for product in products if not product.is_available]
        result = [self._to_dto(product) for product in products]
        if self.cache_service:
            self.cache_service.set(cache_key, result, ttl_seconds=60)
        return result

    def get_product(self, product_id: int) -> ProductReadDTO:
        """Obtiene un producto por ID o lanza ProductNotFoundError."""
        cache_key = f"products:detail:{product_id}"
        if self.cache_service:
            cached_product = self.cache_service.get(cache_key)
            if isinstance(cached_product, ProductReadDTO):
                return cached_product

        product = self.product_repository.get_by_id(product_id)
        if product is None:
            raise ProductNotFoundError(product_id)
        result = self._to_dto(product)
        if self.cache_service:
            self.cache_service.set(cache_key, result, ttl_seconds=60)
        return result

    def sell_product(self, product_id: int, quantity: int = 1) -> ProductReadDTO:
        """Reduce el stock de un producto vendido."""
        product = self.product_repository.get_by_id(product_id)
        if product is None:
            raise ProductNotFoundError(product_id)
        product.sell(quantity)
        updated_product = self.product_repository.save(product)
        self._invalidate_cache()
        return self._to_dto(updated_product)

    def create_product(self, product: Product) -> ProductReadDTO:
        """Crea un nuevo producto en el repositorio."""
        saved_product = self.product_repository.save(product)
        self._invalidate_cache()
        return self._to_dto(saved_product)

    def update_product(self, product_id: int, product: Product) -> ProductReadDTO:
        """Actualiza un producto existente."""
        existing_product = self.product_repository.get_by_id(product_id)
        if existing_product is None:
            raise ProductNotFoundError(product_id)
        product.id = product_id
        updated_product = self.product_repository.save(product)
        self._invalidate_cache()
        return self._to_dto(updated_product)

    def delete_product(self, product_id: int) -> bool:
        """Elimina un producto por ID."""
        deleted = self.product_repository.delete(product_id)
        if deleted:
            self._invalidate_cache()
        return deleted

    def get_available_products(self) -> list[ProductReadDTO]:
        """Retorna solo los productos con stock disponible."""
        return [self._to_dto(product) for product in self.product_repository.list_available()]

    def search_products(self, brand: str | None = None, category: str | None = None) -> list[ProductReadDTO]:
        """Busca productos por filtros simples."""
        if brand:
            products = self.product_repository.get_by_brand(brand)
        elif category:
            products = self.product_repository.get_by_category(category)
        else:
            products = self.product_repository.list_all()
        return [self._to_dto(product) for product in products]

    def _invalidate_cache(self) -> None:
        """Invalida la caché de productos si está disponible."""
        if self.cache_service:
            self.cache_service.clear()

    @staticmethod
    def _to_dto(product: Product) -> ProductReadDTO:
        """Convierte una entidad Product a DTO de salida."""
        return ProductReadDTO(
            id=product.id,
            name=product.name,
            brand=product.brand,
            category=product.category,
            size=product.size,
            color=product.color,
            price=product.price,
            stock=product.stock,
            is_available=product.is_available,
            description=product.description,
        )
