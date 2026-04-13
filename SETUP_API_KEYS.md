# 🔑 Configuración de APIs y Secrets

## ✅ PARA EJECUTAR AHORA (Desarrollo Local)

### 1. **JWT Secret** (REQUERIDO - para autenticación)
**¿Qué es?** Clave para firmar tokens JWT de usuarios.

**Cómo generar:**
```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**Resultado ejemplo:**
```
k7xK8mP9nQ2vL3wRs4tU5yZ6aB7cD8eF9gH0i
```

**Dónde ponerlo:**
```
JWT_SECRET_KEY=tu-valor-generado-aqui
```

---

### 2. **GEMINI API Key** (OPCIONAL - solo si usas Chat IA)
**¿Qué es?** API de Google para inteligencia artificial en el chat.

**¿Es obligatorio?** NO. Sin esto, el chat IA no funciona pero toda la tienda (auth, productos, órdenes) sí.

**Cómo obtener:**
1. Ve a https://aistudio.google.com/app/apikeys
2. Click en "Create API Key"
3. Copia la clave generada

**Dónde ponerlo:**
```
GEMINI_API_KEY=AIza2xK8mP9nQ2vL3wRs4tU5yZ6aB7cD8eF9gH0
```

---

### 3. **REDIS URL** (OPCIONAL - solo si quieres caché ultrarrápido)
**¿Qué es?** Base de datos en memoria para guardar consultas frecentes.

**¿Es obligatorio?** NO. Sin esto, usa caché en memoria RAM (más lento pero funciona).

**Cómo instalar Redis localmente:**

**En Windows (con WSL2 o Docker):**
```powershell
docker run -d -p 6379:6379 redis:latest
```

**O descarga Redis para Windows:**
- Descargar: https://github.com/microsoftarchive/redis/releases
- Descomprimir
- Ejecutar: `redis-server.exe`

**Dónde ponerlo:**
```
REDIS_URL=redis://localhost:6379
```

---

## 🚀 PARA PRODUCCIÓN (Si quieres Pagos + Emails reales)

### 4. **STRIPE API Keys** (Para pagos reales - TODO implementar)

**¿Por qué?** Ahora los pagos son **simulados** (siempre aprueban). Para dinero real necesitas Stripe.

**Cómo obtener:**
1. Ve a https://dashboard.stripe.com
2. Crea cuenta (gratis para testing)
3. Ve a "Developers" → "API Keys"
4. Copia `Secret Key` y `Publishable Key`

**Cómo configurar:**
```
STRIPE_SECRET_KEY=sk_test_xxxxx  # O sk_live_xxxxx en producción
STRIPE_PUBLIC_KEY=pk_test_xxxxx  # O pk_live_xxxxx en producción
```

**Qué cambia en el código:**
```python
# Actualmente (src/infrastructure/payments/payment_service.py):
class LocalPaymentGateway:
    def charge(order):
        return PaymentResult(approved=True, ...)  # Siempre aprueba

# Necesitarías reemplazar con:
class StripePaymentGateway:
    def charge(order):
        stripe.Charge.create(
            amount=int(order.total_amount * 100),
            currency='usd',
            source=token,  # Del cliente
        )
```

---

### 5. **SMTP (Para enviar emails reales - TODO implementar)**

**¿Por qué?** Ahora los emails se guardan **en memoria**. Para enviar reales necesitas SMTP.

**Opciones populares:**

#### Opción A: Gmail (Gratis)
```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=tu-email@gmail.com
SMTP_PASSWORD=tu-app-password  # Especial, no la contraseña normal
```

[Cómo generar App Password en Gmail](https://myaccount.google.com/apppasswords)

#### Opción B: SendGrid (Gratis hasta 100 emails/día)
```
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=SG.xxxxxxxxxxxx  # Tu API key de SendGrid
```

[Obtener API Key SendGrid](https://app.sendgrid.com/settings/api_keys)

#### Opción C: Brevo (Antiguo Sendinblue)
```
SMTP_HOST=smtp-relay.brevo.com
SMTP_PORT=587
SMTP_USER=tu-email@gmail.com
SMTP_PASSWORD=xxxxxxxxxxxx  # Tu clave SMTP
```

---

## 📋 Checklist de Ejecución

### Mínimo (Desarrollo Local sin Chat IA):
```
✅ JWT_SECRET_KEY=<generado>
✅ GEMINI_API_KEY=  (dejar vacío, chat no funciona pero OK)
✅ REDIS_URL=       (dejar vacío, usa memoria)
```
**Comando para ejecutar:**
```powershell
python -m uvicorn src.infrastructure.api.main:app --reload
```

### Completo (Desarrollo + Chat IA):
```
✅ JWT_SECRET_KEY=<generado>
✅ GEMINI_API_KEY=<de Google AI Studio>
✅ REDIS_URL=       (opcional, usa memoria)
```

### Producción (TODO):
```
✅ JWT_SECRET_KEY=<super-secreto>
✅ GEMINI_API_KEY=<producción>
✅ REDIS_URL=redis://producción-servidor
✅ STRIPE_SECRET_KEY=sk_live_xxxxx
✅ SMTP_HOST, SMTP_USER, SMTP_PASSWORD
✅ ENVIRONMENT=production
```

---

## 🔒 Seguridad - Nunca hagas esto:

```
❌ No guardes .env en Git (ya está en .gitignore)
❌ No uses "123456" como JWT_SECRET_KEY
❌ No uses claves de testing en producción (sk_test → sk_live)
❌ No compartas API keys en Slack, GitHub, o email
```

---

## 🧪 Para Verificar que Todo Funciona:

```powershell
# 1. Genera JWT Secret
python -c "import secrets; print(secrets.token_urlsafe(32))"

# 2. Copia a .env
# JWT_SECRET_KEY=<tu-valor>

# 3. Inicia servidor
python -m uvicorn src.infrastructure.api.main:app --reload

# 4. Prueba endpoints:
# GET http://localhost:8000/health  → {"status": "ok"}
# POST http://localhost:8000/auth/register → crear usuario
# POST http://localhost:8000/auth/login → obtener JWT token
```

---

## 📚 Referencias Rápidas

| Servicio | URL | Tiempo | Costo |
|----------|-----|--------|-------|
| Google AI (Gemini) | https://aistudio.google.com | 2 min | Gratis (500k tokens/día) |
| Stripe | https://dashboard.stripe.com | 5 min | 2.9% + $0.30 por transacción |
| SendGrid | https://sendgrid.com | 3 min | Gratis 100 emails/día |
| Brevo SMTP | https://www.brevo.com | 2 min | Gratis 300 emails/día |
| Redis Cloud | https://redis.com/cloud/overview/ | 3 min | Gratis hasta 30MB |

