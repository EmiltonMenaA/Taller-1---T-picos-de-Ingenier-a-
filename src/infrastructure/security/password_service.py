"""Utilidades para hashing y verificación de contraseñas."""

from __future__ import annotations

import hashlib
import hmac
import secrets


class PasswordService:
    """Servicio simple de hashing de contraseñas basado en PBKDF2."""

    def __init__(self, iterations: int = 100_000) -> None:
        self.iterations = iterations

    def hash_password(self, password: str) -> str:
        """Genera un hash seguro para una contraseña."""
        salt = secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), self.iterations)
        return f"pbkdf2_sha256${self.iterations}${salt}${digest.hex()}"

    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verifica una contraseña contra su hash almacenado."""
        try:
            algorithm, iterations, salt, stored_digest = password_hash.split("$", 3)
        except ValueError:
            return False
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), int(iterations))
        return hmac.compare_digest(digest.hex(), stored_digest)
