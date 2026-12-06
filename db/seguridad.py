"""Manejo seguro de contraseñas (solo librería estándar).

La contraseña NUNCA se guarda en texto plano: se guarda "sal$hash" usando
PBKDF2-HMAC-SHA256 con 200,000 iteraciones y una sal aleatoria por usuario.
"""
import hashlib
import hmac
import os

ITERACIONES = 200_000


def _derivar(password: str, sal: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), sal, ITERACIONES)


def hash_password(password: str) -> str:
    sal = os.urandom(16)
    return f"{sal.hex()}${_derivar(password, sal).hex()}"


def verificar_password(password: str, guardado: str | None) -> bool:
    if not guardado or "$" not in guardado:
        return False
    sal_hex, hash_hex = guardado.split("$", 1)
    try:
        esperado = _derivar(password, bytes.fromhex(sal_hex)).hex()
    except ValueError:
        return False
    return hmac.compare_digest(esperado, hash_hex)
