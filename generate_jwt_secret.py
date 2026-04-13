#!/usr/bin/env python3
"""
Script para generar JWT Secret seguro y actualizar .env automáticamente
"""

import secrets
import os
from pathlib import Path


def generate_jwt_secret(length: int = 32) -> str:
    """Genera un JWT Secret criptográficamente seguro."""
    return secrets.token_urlsafe(length)


def update_env_file(secret: str) -> None:
    """Actualiza el archivo .env con el nuevo secret."""
    env_path = Path(".env")
    
    if not env_path.exists():
        print("❌ Archivo .env no encontrado")
        return
    
    # Leer contenido actual
    content = env_path.read_text()
    
    # Reemplazar JWT_SECRET_KEY
    lines = []
    for line in content.split("\n"):
        if line.startswith("JWT_SECRET_KEY="):
            lines.append(f"JWT_SECRET_KEY={secret}")
        else:
            lines.append(line)
    
    # Guardar
    env_path.write_text("\n".join(lines))
    print(f"✅ .env actualizado con nuevo JWT_SECRET_KEY")


def main():
    """Función principal."""
    print("🔐 Generador de JWT Secret Seguro")
    print("=" * 50)
    
    # Generar
    secret = generate_jwt_secret(32)
    print(f"\n✨ Tu nuevo JWT Secret (32 caracteres):")
    print(f"   {secret}")
    
    # Actualizar .env
    print("\n📝 Actualizar .env automáticamente? (s/n)")
    response = input(">> ").strip().lower()
    
    if response == "s":
        update_env_file(secret)
        print("\n✅ Listo para ejecutar:")
        print("   python -m uvicorn src.infrastructure.api.main:app --reload")
    else:
        print("\n⚠️  Recuerda actualizar manualmente en tu .env:")
        print(f"   JWT_SECRET_KEY={secret}")


if __name__ == "__main__":
    main()
