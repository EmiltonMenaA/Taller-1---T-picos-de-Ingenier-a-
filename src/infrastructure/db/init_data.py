from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.infrastructure.db.models import ProductModel, UserModel
from src.infrastructure.security.password_service import PasswordService

DEFAULT_PRODUCTS = [
    {"id": 1, "name": "Air Zoom Pegasus", "brand": "Nike", "category": "Running", "size": 42, "color": "Negro", "price": 120.0, "stock": 5, "description": "Zapatilla de running con gran amortiguación."},
    {"id": 2, "name": "Ultraboost 21", "brand": "Adidas", "category": "Running", "size": 41, "color": "Blanco", "price": 150.0, "stock": 3, "description": "Ideal para largas distancias y retorno de energía."},
    {"id": 3, "name": "Suede Classic", "brand": "Puma", "category": "Casual", "size": 40, "color": "Azul", "price": 80.0, "stock": 10, "description": "Modelo clásico para uso diario."},
    {"id": 4, "name": "Court Vision Low", "brand": "Nike", "category": "Casual", "size": 41, "color": "Blanco", "price": 90.0, "stock": 7, "description": "Estilo urbano versátil."},
    {"id": 5, "name": "Runfalcon 3", "brand": "Adidas", "category": "Running", "size": 43, "color": "Gris", "price": 75.0, "stock": 12, "description": "Ligera y cómoda para entrenamiento."},
    {"id": 6, "name": "Roma Basic", "brand": "Puma", "category": "Formal", "size": 40, "color": "Negro", "price": 110.0, "stock": 4, "description": "Apariencia formal para oficina."},
    {"id": 7, "name": "Zoom Structure", "brand": "Nike", "category": "Running", "size": 44, "color": "Azul", "price": 140.0, "stock": 6, "description": "Mayor soporte para pisada estable."},
    {"id": 8, "name": "Grand Court", "brand": "Adidas", "category": "Casual", "size": 42, "color": "Blanco", "price": 95.0, "stock": 9, "description": "Minimalista y fácil de combinar."},
    {"id": 9, "name": "Smash v2", "brand": "Puma", "category": "Casual", "size": 39, "color": "Rojo", "price": 70.0, "stock": 8, "description": "Diseño casual con gran comodidad."},
    {"id": 10, "name": "Lunar Formal", "brand": "Nike", "category": "Formal", "size": 43, "color": "Marrón", "price": 160.0, "stock": 2, "description": "Zapato formal premium para eventos."},
]


def seed_products(session: Session) -> None:
    """Carga datos iniciales si la tabla de productos está vacía."""
    count = session.execute(select(func.count()).select_from(ProductModel)).scalar_one()
    if count:
        return

    session.add_all([ProductModel(**product) for product in DEFAULT_PRODUCTS])
    session.commit()


def seed_users(session: Session) -> None:
    """Carga usuarios iniciales para pruebas y uso inmediato."""
    count = session.execute(select(func.count()).select_from(UserModel)).scalar_one()
    if count:
        return

    password_service = PasswordService()
    session.add_all(
        [
            UserModel(
                id=1,
                username="admin",
                email="admin@ecommerce.local",
                password_hash=password_service.hash_password("admin123"),
                role="admin",
            ),
            UserModel(
                id=2,
                username="cliente",
                email="cliente@ecommerce.local",
                password_hash=password_service.hash_password("cliente123"),
                role="customer",
            ),
        ]
    )
    session.commit()
