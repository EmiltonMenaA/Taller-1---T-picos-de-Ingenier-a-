from datetime import datetime, timezone

from src.application.chat_service import ChatService
from src.application.dtos import ChatRequestDTO
from src.domain.entities import ChatMessage, Product


class FakeProductRepository:
    def __init__(self, products: list[Product]) -> None:
        self.products = products

    def list_all(self) -> list[Product]:
        return self.products

    def get_by_id(self, product_id: int) -> Product | None:
        for product in self.products:
            if product.id == product_id:
                return product
        return None

    def save(self, product: Product) -> Product:
        return product

    def list_available(self) -> list[Product]:
        return [product for product in self.products if product.is_available]


class FakeChatRepository:
    def __init__(self) -> None:
        self.messages: list[ChatMessage] = []

    def get_session_history(self, session_id: str, limit: int = 6) -> list[ChatMessage]:
        return [message for message in self.messages if message.session_id == session_id][-limit:]

    def save_messages(self, messages: list[ChatMessage]) -> None:
        self.messages.extend(messages)


class FakeResponder:
    def generate_reply(self, message: str, products: list[Product], context) -> str:
        return f"Respuesta para: {message} con {len(products)} productos"


def test_chat_service_persists_user_and_assistant_messages() -> None:
    product_repository = FakeProductRepository(
        [Product(id=1, name="Air Zoom Pegasus", brand="Nike", category="Running", size=42, color="Negro", price=120.0, stock=5)]
    )
    chat_repository = FakeChatRepository()
    service = ChatService(product_repository, chat_repository, FakeResponder())

    response = service.process_message(ChatRequestDTO(session_id="user123", message="Hola, busco zapatos para correr"))

    assert response.session_id == "user123"
    assert response.user_message == "Hola, busco zapatos para correr"
    assert response.assistant_message.startswith("Respuesta para:")
    assert len(chat_repository.messages) == 2
    assert chat_repository.messages[0].role == "user"
    assert chat_repository.messages[1].role == "assistant"
    assert isinstance(response.timestamp, datetime)
    assert response.timestamp.tzinfo == timezone.utc
