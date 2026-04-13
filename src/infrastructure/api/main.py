"""Aplicación FastAPI para el e-commerce con chat inteligente y funciones avanzadas."""

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from src.application.auth_service import AuthService
from src.application.cart_service import CartService
from src.application.chat_service import ChatService
from src.application.dtos import (
    AuthUserDTO,
    CartItemDTO,
    CartResponseDTO,
    ChatHistoryDTO,
    ChatRequestDTO,
    ChatResponseDTO,
    MessageResponseDTO,
    OrderCreateDTO,
    OrderListResponseDTO,
    OrderResponseDTO,
    ProductDTO,
    ProductListResponseDTO,
    ProductReadDTO,
    ProductSaleRequestDTO,
    TokenResponseDTO,
    UserCreateDTO,
    UserLoginDTO,
)
from src.application.order_service import OrderService
from src.application.product_service import ProductService
from src.config import get_settings
from src.domain.entities import Product, User
from src.domain.exceptions import (
    AuthenticationError,
    AuthorizationError,
    CartError,
    ChatServiceError,
    DomainError,
    InsufficientStockError,
    InvalidProductDataError,
    OrderError,
    PaymentError,
    ProductNotFoundError,
)
from src.infrastructure.auth.deps import get_auth_service, get_current_user, require_role
from src.infrastructure.cache.cache_service import RedisCacheService
from src.infrastructure.db.database import SessionLocal, get_db, init_db
from src.infrastructure.db.init_data import seed_products, seed_users
from src.infrastructure.llm_providers.gemini_service import GeminiChatResponder
from src.infrastructure.notifications.email_service import EmailSender, LoggingEmailSender
from src.infrastructure.observability.metrics_service import MetricsCollector, MetricsTimer
from src.infrastructure.payments.payment_service import LocalPaymentGateway, PaymentGateway
from src.infrastructure.repositories.cart_repository import SQLAlchemyCartRepository
from src.infrastructure.repositories.chat_repository import SQLAlchemyChatRepository
from src.infrastructure.repositories.order_repository import SQLAlchemyOrderRepository
from src.infrastructure.repositories.product_repository import SQLAlchemyProductRepository
from src.infrastructure.repositories.user_repository import SQLAlchemyUserRepository

settings = get_settings()
metrics_collector = MetricsCollector()
frontend_dir = Path(__file__).resolve().parents[1] / "frontend"


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Inicializa la base de datos y carga datos de ejemplo al arrancar la app."""
    init_db()
    with SessionLocal() as session:
        seed_products(session)
        seed_users(session)
    yield


app = FastAPI(title=settings.app_name, description="API REST de e-commerce de zapatos con chat inteligente y nivel avanzado", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if frontend_dir.exists():
    app.mount("/app", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")


@app.middleware("http")
async def collect_metrics(request: Request, call_next):
    """Registra métricas de latencia y conteo por petición."""
    timer = MetricsTimer()
    response = await call_next(request)
    metrics_collector.observe(request.method, request.url.path, response.status_code, timer.elapsed())
    return response


@lru_cache
def get_cache_service() -> RedisCacheService:
    """Inyecta la caché con soporte opcional para Redis."""
    return RedisCacheService(settings.redis_url)


@lru_cache
def get_payment_gateway() -> PaymentGateway:
    """Inyecta el gateway de pago local."""
    return LocalPaymentGateway()


@lru_cache
def get_email_sender() -> EmailSender:
    """Inyecta el remitente de correos local."""
    return LoggingEmailSender()


def get_product_repository(session: Session = Depends(get_db)) -> SQLAlchemyProductRepository:
    """Inyecta el repositorio de productos."""
    return SQLAlchemyProductRepository(session)


def get_chat_repository(session: Session = Depends(get_db)) -> SQLAlchemyChatRepository:
    """Inyecta el repositorio de chat."""
    return SQLAlchemyChatRepository(session)


def get_user_repository(session: Session = Depends(get_db)) -> SQLAlchemyUserRepository:
    """Inyecta el repositorio de usuarios."""
    return SQLAlchemyUserRepository(session)


def get_cart_repository(session: Session = Depends(get_db)) -> SQLAlchemyCartRepository:
    """Inyecta el repositorio de carrito."""
    return SQLAlchemyCartRepository(session)


def get_order_repository(session: Session = Depends(get_db)) -> SQLAlchemyOrderRepository:
    """Inyecta el repositorio de órdenes."""
    return SQLAlchemyOrderRepository(session)


def get_gemini_responder() -> GeminiChatResponder:
    """Inyecta el proveedor Gemini."""
    return GeminiChatResponder(api_key=settings.gemini_api_key, model_name=settings.gemini_model)


def get_product_service(repository: SQLAlchemyProductRepository = Depends(get_product_repository)) -> ProductService:
    """Inyecta el servicio de productos con caché compartida."""
    return ProductService(repository, cache_service=get_cache_service())


def get_chat_service(
    product_repository: SQLAlchemyProductRepository = Depends(get_product_repository),
    chat_repository: SQLAlchemyChatRepository = Depends(get_chat_repository),
    responder: GeminiChatResponder = Depends(get_gemini_responder),
) -> ChatService:
    """Inyecta el servicio de chat."""
    return ChatService(product_repository, chat_repository, responder, history_limit=settings.chat_history_limit)


def get_cart_service(
    cart_repository: SQLAlchemyCartRepository = Depends(get_cart_repository),
    product_repository: SQLAlchemyProductRepository = Depends(get_product_repository),
) -> CartService:
    """Inyecta el servicio de carrito."""
    return CartService(cart_repository, product_repository)


def get_order_service(
    order_repository: SQLAlchemyOrderRepository = Depends(get_order_repository),
    cart_repository: SQLAlchemyCartRepository = Depends(get_cart_repository),
    product_repository: SQLAlchemyProductRepository = Depends(get_product_repository),
    user_repository: SQLAlchemyUserRepository = Depends(get_user_repository),
) -> OrderService:
    """Inyecta el servicio de órdenes."""
    return OrderService(order_repository, cart_repository, product_repository, user_repository, get_payment_gateway(), get_email_sender())


def product_from_dto(dto: ProductDTO, product_id: int | None = None) -> Product:
    """Convierte un DTO de producto en una entidad de dominio."""
    return Product(
        id=product_id if product_id is not None else dto.id,
        name=dto.name,
        brand=dto.brand,
        category=dto.category,
        size=dto.size,
        color=dto.color,
        price=dto.price,
        stock=dto.stock,
        description=dto.description,
    )


def user_to_dto(user: User) -> AuthUserDTO:
    """Convierte una entidad de usuario en su DTO público."""
    return AuthUserDTO(id=user.id, username=user.username, email=user.email, role=user.role)


@app.get("/")
def root() -> dict[str, object]:
    """Retorna información básica de la API."""
    return {
        "name": settings.app_name,
        "version": "0.2.0",
        "features": ["auth-jwt", "roles", "cart", "orders", "payments", "email", "redis-cache", "prometheus-metrics"],
        "endpoints": [
            "/products",
            "/chat",
            "/chat/history/{session_id}",
            "/auth/register",
            "/auth/login",
            "/cart",
            "/orders/checkout",
            "/metrics",
            "/health",
        ],
    }


@app.get("/health")
def health() -> dict[str, str]:
    """Health check del servicio."""
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/metrics")
def metrics() -> PlainTextResponse:
    """Expone métricas en formato Prometheus."""
    return PlainTextResponse(metrics_collector.render(), media_type="text/plain; version=0.0.4")


@app.post("/auth/register", response_model=AuthUserDTO)
def register_user(request: UserCreateDTO, service: AuthService = Depends(get_auth_service)) -> AuthUserDTO:
    """Registra un usuario nuevo."""
    return service.register(request)


@app.post("/auth/login", response_model=TokenResponseDTO)
def login_user(request: UserLoginDTO, service: AuthService = Depends(get_auth_service)) -> TokenResponseDTO:
    """Autentica a un usuario y retorna un JWT."""
    return service.login(request)


@app.get("/auth/me", response_model=AuthUserDTO)
def current_user_profile(current_user: User = Depends(get_current_user)) -> AuthUserDTO:
    """Retorna el perfil del usuario autenticado."""
    return user_to_dto(current_user)


@app.get("/products", response_model=ProductListResponseDTO)
def list_products(
    brand: str | None = Query(default=None),
    category: str | None = Query(default=None),
    available: bool | None = Query(default=None),
    service: ProductService = Depends(get_product_service),
) -> ProductListResponseDTO:
    """Lista productos con filtros opcionales."""
    items = service.list_products(brand=brand, category=category, available=available)
    return ProductListResponseDTO(items=items, total=len(items))


@app.get("/products/{product_id}", response_model=ProductReadDTO)
def get_product(product_id: int, service: ProductService = Depends(get_product_service)) -> ProductReadDTO:
    """Obtiene un producto por su ID."""
    try:
        return service.get_product(product_id)
    except ProductNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@app.post("/admin/products", response_model=ProductReadDTO)
def create_product(
    request: ProductDTO,
    service: ProductService = Depends(get_product_service),
    _: User = Depends(require_role("admin")),
) -> ProductReadDTO:
    """Crea un producto nuevo, protegido por rol admin."""
    return service.create_product(product_from_dto(request))


@app.put("/admin/products/{product_id}", response_model=ProductReadDTO)
def update_product(
    product_id: int,
    request: ProductDTO,
    service: ProductService = Depends(get_product_service),
    _: User = Depends(require_role("admin")),
) -> ProductReadDTO:
    """Actualiza un producto, protegido por rol admin."""
    return service.update_product(product_id, product_from_dto(request, product_id=product_id))


@app.delete("/admin/products/{product_id}")
def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
    _: User = Depends(require_role("admin")),
) -> MessageResponseDTO:
    """Elimina un producto, protegido por rol admin."""
    deleted = service.delete_product(product_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return MessageResponseDTO(detail="Producto eliminado")


@app.post("/products/{product_id}/sell", response_model=ProductReadDTO)
def sell_product(
    product_id: int,
    request: ProductSaleRequestDTO,
    service: ProductService = Depends(get_product_service),
) -> ProductReadDTO:
    """Registra una venta y reduce el stock del producto."""
    try:
        return service.sell_product(product_id, request.quantity)
    except ProductNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except (InvalidProductDataError, InsufficientStockError) as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@app.post("/chat", response_model=ChatResponseDTO)
def chat(request: ChatRequestDTO, service: ChatService = Depends(get_chat_service)) -> ChatResponseDTO:
    """Procesa un mensaje de chat con memoria conversacional."""
    try:
        return service.process_message(request)
    except ChatServiceError as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)) from exc


@app.get("/chat/history/{session_id}", response_model=list[ChatHistoryDTO])
def get_chat_history(session_id: str, limit: int = Query(default=10, ge=1), service: ChatService = Depends(get_chat_service)) -> list[ChatHistoryDTO]:
    """Retorna el historial de una sesión de chat."""
    messages = service.get_session_history(session_id, limit=limit)
    return [ChatHistoryDTO(id=message.id, role=message.role, message=message.message, timestamp=message.timestamp) for message in messages]


@app.delete("/chat/history/{session_id}")
def delete_chat_history(session_id: str, service: ChatService = Depends(get_chat_service)) -> dict[str, int]:
    """Elimina el historial de una sesión de chat."""
    deleted = service.clear_session_history(session_id)
    return {"deleted": deleted}


@app.get("/cart", response_model=CartResponseDTO)
def get_cart(current_user: User = Depends(get_current_user), service: CartService = Depends(get_cart_service)) -> CartResponseDTO:
    """Obtiene el carrito del usuario autenticado."""
    return service.get_cart(current_user.id or 0)


@app.post("/cart/items", response_model=CartResponseDTO)
def add_cart_item(request: CartItemDTO, current_user: User = Depends(get_current_user), service: CartService = Depends(get_cart_service)) -> CartResponseDTO:
    """Agrega un producto al carrito."""
    return service.add_item(current_user.id or 0, request.product_id, request.quantity)


@app.delete("/cart/items/{product_id}", response_model=CartResponseDTO)
def remove_cart_item(product_id: int, current_user: User = Depends(get_current_user), service: CartService = Depends(get_cart_service)) -> CartResponseDTO:
    """Elimina un producto del carrito."""
    return service.remove_item(current_user.id or 0, product_id)


@app.delete("/cart/clear", response_model=MessageResponseDTO)
def clear_cart(current_user: User = Depends(get_current_user), service: CartService = Depends(get_cart_service)) -> MessageResponseDTO:
    """Vacía el carrito del usuario autenticado."""
    service.clear_cart(current_user.id or 0)
    return MessageResponseDTO(detail="Carrito vaciado")


@app.post("/orders/checkout", response_model=OrderResponseDTO)
def checkout_order(
    request: OrderCreateDTO,
    current_user: User = Depends(get_current_user),
    service: OrderService = Depends(get_order_service),
) -> OrderResponseDTO:
    """Genera una orden desde el carrito del usuario autenticado."""
    return service.checkout(current_user.id or 0, request.shipping_email)


@app.get("/orders", response_model=OrderListResponseDTO)
def list_orders(current_user: User = Depends(get_current_user), service: OrderService = Depends(get_order_service)) -> OrderListResponseDTO:
    """Lista las órdenes del usuario autenticado."""
    return OrderListResponseDTO(items=service.get_orders(current_user.id or 0))


@app.get("/orders/{order_id}", response_model=OrderResponseDTO)
def get_order(order_id: int, current_user: User = Depends(get_current_user), service: OrderService = Depends(get_order_service)) -> OrderResponseDTO:
    """Obtiene una orden específica del usuario autenticado."""
    try:
        return service.get_order(current_user.id or 0, order_id)
    except OrderError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@app.exception_handler(AuthenticationError)
def handle_authentication(_: Request, exc: AuthenticationError) -> JSONResponse:
    return JSONResponse(status_code=401, content={"detail": str(exc)})


@app.exception_handler(AuthorizationError)
def handle_authorization(_: Request, exc: AuthorizationError) -> JSONResponse:
    return JSONResponse(status_code=403, content={"detail": str(exc)})


@app.exception_handler(CartError)
def handle_cart(_: Request, exc: CartError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(OrderError)
def handle_order(_: Request, exc: OrderError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(PaymentError)
def handle_payment(_: Request, exc: PaymentError) -> JSONResponse:
    return JSONResponse(status_code=402, content={"detail": str(exc)})


@app.exception_handler(ProductNotFoundError)
def handle_not_found(_: Request, exc: ProductNotFoundError) -> JSONResponse:
    """Convierte errores de producto no encontrado en respuesta HTTP 404."""
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(InsufficientStockError)
def handle_conflict(_: Request, exc: InsufficientStockError) -> JSONResponse:
    """Convierte errores de stock en HTTP 409."""
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(InvalidProductDataError)
def handle_invalid(_: Request, exc: InvalidProductDataError) -> JSONResponse:
    """Convierte errores de validación en HTTP 422."""
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(DomainError)
def handle_domain(_: Request, exc: DomainError) -> JSONResponse:
    """Convierte errores de dominio restantes en HTTP 400."""
    return JSONResponse(status_code=400, content={"detail": str(exc)})
