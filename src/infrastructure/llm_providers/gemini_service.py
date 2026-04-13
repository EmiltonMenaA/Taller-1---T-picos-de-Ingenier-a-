from __future__ import annotations

from src.config import get_settings
from src.domain.entities import ChatContext, Product


class GeminiChatResponder:
    """Proveedor de respuestas basado en Google Gemini con fallback local."""

    def __init__(self, api_key: str | None = None, model_name: str | None = None) -> None:
        """Inicializa el proveedor usando configuración global o parámetros explícitos."""
        settings = get_settings()
        self.api_key = api_key or settings.gemini_api_key
        self.model_name = model_name or settings.gemini_model or "gemini-2.5-flash"

    def generate_reply(self, message: str, products: list[Product], context: ChatContext) -> str:
        """Genera una respuesta de IA o un fallback determinista si Gemini no está disponible."""
        if self.api_key:
            response = self._generate_with_gemini(message, products, context)
            if response:
                return response
        return self._fallback_reply(message, products, context)

    def generate_response(self, user_message: str, products: list[Product], context: ChatContext) -> str:
        """Alias compatible con la especificación del taller."""
        return self.generate_reply(user_message, products, context)

    def _generate_with_gemini(self, message: str, products: list[Product], context: ChatContext) -> str:
        """Invoca la API de Gemini para generar una respuesta contextual."""
        try:
            import google.generativeai as genai
        except Exception:
            return ""

        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel(self.model_name)
        prompt = self._build_prompt(message, products, context)
        response = model.generate_content(prompt)
        text = getattr(response, "text", "") or ""
        return text.strip()

    def _build_prompt(self, message: str, products: list[Product], context: ChatContext) -> str:
        """Construye el prompt con productos e historial conversacional."""
        product_lines = "\n".join(
            f"- {product.name} | Marca: {product.brand} | Categoría: {product.category} | Talla: {product.size} | Color: {product.color} | Precio: ${product.price:.2f} | Stock: {product.stock}"
            for product in products
        ) or "No hay productos disponibles."

        return (
            "Eres un asistente de e-commerce de zapatos. Responde siempre en español, de forma útil y breve. "
            "Usa únicamente los productos disponibles y no inventes stock.\n\n"
            f"Historial reciente:\n{context.format_for_prompt(limit=6)}\n\n"
            f"Productos disponibles:\n{product_lines}\n\n"
            f"Mensaje actual del usuario:\n{message}\n"
        )

    def _fallback_reply(self, message: str, products: list[Product], context: ChatContext) -> str:
        """Genera una respuesta local simple cuando no hay acceso a Gemini."""
        normalized = message.lower()
        matches = [product for product in products if self._matches(product, normalized)]
        if matches:
            suggestions = "\n".join(
                f"- {product.name} ({product.brand}, talla {product.size}, ${product.price:.2f}, stock {product.stock})"
                for product in matches[:3]
            )
            return (
                "Tengo estas opciones que encajan con tu búsqueda:\n"
                f"{suggestions}\n"
                "Si quieres, dime tu talla o presupuesto y afino la recomendación."
            )

        if "talla" in normalized:
            return "Dime la marca o el tipo de zapato que buscas y reviso el inventario disponible para esa talla."

        if context.messages:
            return "Retomando la conversación: sigo viendo opciones disponibles. Cuéntame tu talla, color o marca preferida."

        return "Puedo ayudarte a encontrar zapatos por marca, categoría, talla, color o presupuesto. ¿Qué estás buscando?"

    @staticmethod
    def _matches(product: Product, normalized_message: str) -> bool:
        """Determina si un producto coincide con el texto de búsqueda."""
        tokens = [product.name, product.brand, product.category, product.color, str(product.size)]
        return any(token.lower() in normalized_message for token in tokens)
