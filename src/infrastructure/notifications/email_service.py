"""Servicio de correo con fallback local."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class EmailMessage:
    """Correo enviado por la aplicación."""

    to: str
    subject: str
    body: str


class EmailSender:
    """Contrato para envío de correos."""

    def send(self, to: str, subject: str, body: str) -> None:
        raise NotImplementedError


@dataclass
class LoggingEmailSender(EmailSender):
    """Implementación local que registra los correos enviados."""

    sent_messages: list[EmailMessage] = field(default_factory=list)

    def send(self, to: str, subject: str, body: str) -> None:
        self.sent_messages.append(EmailMessage(to=to, subject=subject, body=body))
