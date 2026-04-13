# E-commerce Chat AI

API REST de e-commerce de zapatos con arquitectura limpia en `src/`, persistencia SQLite y chat conversacional con Gemini.

## Características

- Catálogo de productos con filtros por marca, categoría y disponibilidad.
- Autenticación JWT con roles `admin` y `customer`.
- Carrito de compras por usuario autenticado.
- Sistema de órdenes con checkout, pago simulado, email local y reducción de stock.
- Chat con memoria conversacional por `session_id`.
- Caché opcional con Redis para productos.
- Métricas expuestas en formato Prometheus en `/metrics`.
- CI/CD básico con GitHub Actions.
- Persistencia en SQLite con SQLAlchemy.
- Integración opcional con Google Gemini y fallback local.

## Estructura

- `src/config.py`: configuración global.
- `src/domain`: entidades, contratos y excepciones.
- `src/application`: casos de uso y DTOs.
- `src/infrastructure/api`: aplicación FastAPI.
- `src/infrastructure/db`: base de datos, modelos y datos iniciales.
- `src/infrastructure/repositories`: implementaciones SQLAlchemy.
- `src/infrastructure/security`: JWT y hashing de contraseñas.
- `src/infrastructure/cache`: caché opcional con Redis.
- `src/infrastructure/payments`: gateway de pago local.
- `src/infrastructure/notifications`: envío de emails local.
- `src/infrastructure/observability`: métricas estilo Prometheus.
- `tests`: pruebas unitarias.

## Requisitos

- Python 3.11 o superior.

## Instalación

```bash
pip install -r requirements.txt
```

## Variables de entorno

**⚡ Quickstart (1 minuto):**

```bash
# 1. Copia plantilla
copy .env.example .env

# 2. Genera JWT Secret seguro
python generate_jwt_secret.py

# 3. ¡Listo!
```

**Valores mínimos requeridos:**
- `JWT_SECRET_KEY`: Clave para firmar tokens

**Opcionales (para funcionalidades extra):**
- `GEMINI_API_KEY`: Para chat IA (obtén en https://aistudio.google.com/app/apikeys)
- `REDIS_URL`: Para caché ultrarrápido (ej: `redis://localhost:6379`)

**📖 Guía detallada:** Ver [SETUP_API_KEYS.md](SETUP_API_KEYS.md) para todas las APIs (Stripe, SMTP, etc)

## Ejecutar la API

```bash
# Modo desarrollo (con auto-reload)
python -m uvicorn src.infrastructure.api.main:app --reload

# Modo producción
python -m uvicorn src.infrastructure.api.main:app --host 0.0.0.0 --port 8000
```

**✅ Verificar que funciona:**
```bash
# En otra terminal:
curl http://localhost:8000/health
# Respuesta: {"status": "ok"}
```

## Frontend - CaféSteps ☕

**Interfaz moderna de usuario con tema café**

Abre en el navegador:
```
http://localhost:8000/docs  → Swagger UI (documentación interactiva)
file:///path/to/src/infrastructure/frontend/index.html  → Frontend HTML
```

**Features del Frontend:**
- 🏠 Dashboard con estadísticas
- 🔍 Búsqueda y filtros de productos
- 🛒 Carrito persistente en localStorage
- 👤 Autenticación JWT integrada
- 📦 Historial de órdenes
- 🎨 Diseño responsivo con tema café

**Credenciales de debug:**
```
Usuario: admin | Contraseña: admin123
Usuario: cliente | Contraseña: cliente123
```

## Endpoints

- `GET /`
- `GET /health`
- `GET /metrics`
- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`
- `GET /products`
- `GET /products/{product_id}`
- `POST /admin/products`
- `PUT /admin/products/{product_id}`
- `DELETE /admin/products/{product_id}`
- `POST /products/{product_id}/sell`
- `GET /cart`
- `POST /cart/items`
- `DELETE /cart/items/{product_id}`
- `DELETE /cart/clear`
- `POST /orders/checkout`
- `GET /orders`
- `GET /orders/{order_id}`
- `POST /chat`
- `GET /chat/history/{session_id}`
- `DELETE /chat/history/{session_id}`

## Pruebas

```bash
pytest
```

## Docker

```bash
docker compose up --build
```

## Documentación interactiva

- Swagger UI: http://localhost:8000/docs
- Redoc: http://localhost:8000/redoc
