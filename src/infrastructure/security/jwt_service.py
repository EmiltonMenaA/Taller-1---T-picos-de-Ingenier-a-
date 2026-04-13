"""Implementación mínima de JWT usando la biblioteca estándar."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from datetime import datetime, timedelta, timezone


class JWTService:
    """Genera y valida tokens JWT HS256 sin dependencias externas."""

    def __init__(self, secret_key: str, issuer: str = "e-commerce-chat-ai") -> None:
        self.secret_key = secret_key
        self.issuer = issuer

    def create_token(self, subject: str, role: str, expires_minutes: int = 60) -> str:
        """Crea un token firmado con expiración."""
        now = datetime.now(timezone.utc)
        payload = {
            "sub": subject,
            "role": role,
            "iss": self.issuer,
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=expires_minutes)).timestamp()),
        }
        header = {"alg": "HS256", "typ": "JWT"}
        return self._encode(header, payload)

    def decode_token(self, token: str) -> dict[str, object]:
        """Valida y decodifica un token JWT."""
        header, payload, signature = token.split(".")
        signing_input = f"{header}.{payload}".encode("utf-8")
        expected_signature = self._sign(signing_input)
        if not hmac.compare_digest(signature, expected_signature):
            raise ValueError("Invalid token signature")

        decoded_payload = json.loads(self._b64decode(payload))
        if int(decoded_payload.get("exp", 0)) < int(time.time()):
            raise ValueError("Token expired")
        return decoded_payload

    def _encode(self, header: dict[str, object], payload: dict[str, object]) -> str:
        header_part = self._b64encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
        payload_part = self._b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        signature = self._sign(f"{header_part}.{payload_part}".encode("utf-8"))
        return f"{header_part}.{payload_part}.{signature}"

    def _sign(self, signing_input: bytes) -> str:
        digest = hmac.new(self.secret_key.encode("utf-8"), signing_input, hashlib.sha256).digest()
        return self._b64encode(digest)

    @staticmethod
    def _b64encode(data: bytes) -> str:
        return base64.urlsafe_b64encode(data).rstrip(b"=").decode("utf-8")

    @staticmethod
    def _b64decode(value: str) -> str:
        padding = "=" * (-len(value) % 4)
        return base64.urlsafe_b64decode(f"{value}{padding}").decode("utf-8")
