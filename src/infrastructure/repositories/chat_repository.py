from sqlalchemy import select
from sqlalchemy.orm import Session

from src.domain.entities import ChatMessage
from src.infrastructure.db.models import ChatMessageModel


class SQLAlchemyChatRepository:
    """Repositorio SQLAlchemy para almacenar historial de chat."""

    def __init__(self, session: Session) -> None:
        """Recibe una sesión de base de datos activa."""
        self.session = session

    def get_session_history(self, session_id: str, limit: int = 6) -> list[ChatMessage]:
        """Retorna el historial cronológico de una sesión."""
        rows = (
            self.session.execute(
                select(ChatMessageModel)
                .where(ChatMessageModel.session_id == session_id)
                .order_by(ChatMessageModel.timestamp.desc())
                .limit(limit)
            )
            .scalars()
            .all()
        )
        return [self._to_entity(row) for row in reversed(rows)]

    def save_messages(self, messages: list[ChatMessage]) -> None:
        """Guarda una lista de mensajes en una sola transacción."""
        self.session.add_all([self._to_model(message) for message in messages])
        self.session.commit()

    def save_message(self, message: ChatMessage) -> ChatMessage:
        """Guarda un único mensaje y retorna la entidad persistida."""
        model = self._to_model(message)
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return self._to_entity(model)

    def get_recent_messages(self, session_id: str, count: int) -> list[ChatMessage]:
        """Retorna los últimos mensajes de una sesión en orden cronológico."""
        return self.get_session_history(session_id, limit=count)

    def delete_session_history(self, session_id: str) -> int:
        """Elimina el historial de una sesión y retorna la cantidad borrada."""
        rows = self.session.execute(select(ChatMessageModel).where(ChatMessageModel.session_id == session_id)).scalars().all()
        deleted_count = len(rows)
        for row in rows:
            self.session.delete(row)
        self.session.commit()
        return deleted_count

    @staticmethod
    def _to_entity(model: ChatMessageModel) -> ChatMessage:
        """Convierte un modelo ORM a entidad de dominio."""
        return ChatMessage(
            id=model.id,
            session_id=model.session_id,
            role=model.role,
            message=model.message,
            timestamp=model.timestamp,
        )

    @staticmethod
    def _to_model(message: ChatMessage) -> ChatMessageModel:
        """Convierte una entidad de dominio a modelo ORM."""
        return ChatMessageModel(
            session_id=message.session_id,
            role=message.role,
            message=message.message,
            timestamp=message.timestamp,
        )
