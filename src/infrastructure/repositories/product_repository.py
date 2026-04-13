from sqlalchemy import select
from sqlalchemy.orm import Session

from src.domain.entities import Product
from src.infrastructure.db.models import ProductModel


class SQLAlchemyProductRepository:
    """Repositorio SQLAlchemy para persistir productos."""

    def __init__(self, session: Session) -> None:
        """Recibe una sesión de base de datos activa."""
        self.session = session

    def list_all(self) -> list[Product]:
        """Retorna todos los productos ordenados por ID."""
        products = self.session.execute(select(ProductModel).order_by(ProductModel.id.asc())).scalars().all()
        return [self._to_entity(product) for product in products]

    def get_by_id(self, product_id: int) -> Product | None:
        """Busca un producto por su ID."""
        model = self.session.get(ProductModel, product_id)
        return self._to_entity(model) if model else None

    def save(self, product: Product) -> Product:
        """Crea o actualiza un producto."""
        if product.id is None:
            model = ProductModel(
                name=product.name,
                brand=product.brand,
                category=product.category,
                size=product.size,
                color=product.color,
                price=product.price,
                stock=product.stock,
                description=product.description,
            )
            self.session.add(model)
            self.session.commit()
            self.session.refresh(model)
            return self._to_entity(model)

        model = self.session.get(ProductModel, product.id)
        if model is None:
            raise ValueError(f"Product with id {product.id} does not exist")

        model.name = product.name
        model.brand = product.brand
        model.category = product.category
        model.size = product.size
        model.color = product.color
        model.price = product.price
        model.stock = product.stock
        model.description = product.description
        self.session.commit()
        self.session.refresh(model)
        return self._to_entity(model)

    def list_available(self) -> list[Product]:
        """Retorna productos con stock disponible."""
        return [product for product in self.list_all() if product.is_available]

    def delete(self, product_id: int) -> bool:
        """Elimina un producto y retorna True si existía."""
        model = self.session.get(ProductModel, product_id)
        if model is None:
            return False
        self.session.delete(model)
        self.session.commit()
        return True

    def get_by_brand(self, brand: str) -> list[Product]:
        """Retorna productos filtrados por marca."""
        products = self.session.execute(select(ProductModel).where(ProductModel.brand.ilike(f"%{brand}%"))).scalars().all()
        return [self._to_entity(product) for product in products]

    def get_by_category(self, category: str) -> list[Product]:
        """Retorna productos filtrados por categoría."""
        products = self.session.execute(select(ProductModel).where(ProductModel.category.ilike(f"%{category}%"))).scalars().all()
        return [self._to_entity(product) for product in products]

    @staticmethod
    def _to_entity(model: ProductModel) -> Product:
        """Convierte un modelo ORM a una entidad de dominio."""
        return Product(
            id=model.id,
            name=model.name,
            brand=model.brand,
            category=model.category,
            size=model.size,
            color=model.color,
            price=float(model.price),
            stock=model.stock,
            description=model.description,
        )
