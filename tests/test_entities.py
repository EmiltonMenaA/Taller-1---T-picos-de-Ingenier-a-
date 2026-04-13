from datetime import datetime, timezone

import pytest

from src.domain.entities import ChatContext, ChatMessage, Product
from src.domain.exceptions import InvalidProductDataError, InsufficientStockError


def test_product_validates_price_and_stock() -> None:
    with pytest.raises(InvalidProductDataError):
        Product(id=1, name="", brand="Nike", category="Running", size=42, color="Negro", price=120.0, stock=1)

    with pytest.raises(InvalidProductDataError):
        Product(id=1, name="Air Zoom", brand="Nike", category="Running", size=42, color="Negro", price=0, stock=1)

    with pytest.raises(InvalidProductDataError):
        Product(id=1, name="Air Zoom", brand="Nike", category="Running", size=42, color="Negro", price=120.0, stock=-1)


def test_product_stock_helpers() -> None:
    product = Product(id=1, name="Air Zoom", brand="Nike", category="Running", size=42, color="Negro", price=120.0, stock=5)
    assert product.is_available is True
    product.reduce_stock(2)
    assert product.stock == 3
    product.increase_stock(2)
    assert product.stock == 5

    with pytest.raises(InsufficientStockError):
        product.reduce_stock(99)


def test_chat_message_and_context_formatting() -> None:
    user_message = ChatMessage(id=1, session_id="session-1", role="user", message="Hola")
    assistant_message = ChatMessage(id=2, session_id="session-1", role="assistant", message="Hola, dime qué buscas")
    context = ChatContext(session_id="session-1", messages=[user_message, assistant_message], max_messages=6)

    assert user_message.is_from_user() is True
    assert assistant_message.is_from_assistant() is True
    assert user_message.timestamp.tzinfo == timezone.utc or isinstance(user_message.timestamp, datetime)
    assert context.get_recent_messages() == [user_message, assistant_message]
    assert "Usuario: Hola" in context.format_for_prompt()
    assert "Asistente: Hola, dime qué buscas" in context.format_for_prompt()
