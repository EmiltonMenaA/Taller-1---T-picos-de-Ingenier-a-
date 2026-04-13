from typing import Protocol

from src.application.dtos import ChatRequestDTO, ChatResponseDTO
from src.domain.entities import ChatContext, ChatMessage, Product
from src.domain.exceptions import ChatServiceError
from src.domain.repositories import IChatRepository, IProductRepository


class IChatResponder(Protocol):
    """Contrato para proveedores de respuestas conversacionales."""

    def generate_reply(self, message: str, products: list[Product], context: ChatContext) -> str:
        ...


class ChatService:
    """Servicio de aplicación que orquesta el flujo de chat con IA."""

    def __init__(
        self,
        product_repository: IProductRepository,
        chat_repository: IChatRepository,
        responder: IChatResponder,
        history_limit: int = 6,
    ) -> None:
        """Inyecta repositorios y proveedor de IA."""
        self.product_repository = product_repository
        self.chat_repository = chat_repository
        self.responder = responder
        self.history_limit = history_limit

    def process_message(self, request: ChatRequestDTO) -> ChatResponseDTO:
        """Procesa un mensaje, genera respuesta y persiste ambos lados del chat."""
        try:
            products = self.product_repository.list_available()
            history = self.chat_repository.get_session_history(request.session_id, limit=self.history_limit)
            context = ChatContext(session_id=request.session_id, messages=history)

            assistant_reply = self.responder.generate_reply(request.message, products, context)
            user_message = ChatMessage(session_id=request.session_id, role="user", message=request.message)
            assistant_message = ChatMessage(session_id=request.session_id, role="assistant", message=assistant_reply)
            self.chat_repository.save_messages([user_message, assistant_message])

            return ChatResponseDTO(
                session_id=request.session_id,
                user_message=request.message,
                assistant_message=assistant_reply,
                timestamp=assistant_message.timestamp,
            )
        except Exception as exc:  # pragma: no cover - protective wrapper
            raise ChatServiceError() from exc

    def get_session_history(self, session_id: str, limit: int = 10) -> list[ChatMessage]:
        """Obtiene el historial cronológico de una sesión."""
        return self.chat_repository.get_session_history(session_id, limit=limit)

    def clear_session_history(self, session_id: str) -> int:
        """Elimina el historial de una sesión."""
        return self.chat_repository.delete_session_history(session_id)
