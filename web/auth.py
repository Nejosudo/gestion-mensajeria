"""Utilidades de autenticación y verificación de permisos para la API web."""

import hashlib
import hmac
import os
import secrets
import time
from fastapi import Cookie, HTTPException, status
from database import database as db

SESSION_COOKIE_NAME = "mensajeria_session"
SESSION_TTL_SECONDS = 60 * 60 * 12  # 12 horas

# Secreto estable entre invocaciones serverless (recomendado definir MENSAJERIA_WEB_SECRET en Vercel)
_raw_secret = (
    os.environ.get("MENSAJERIA_WEB_SECRET")
    or os.environ.get("DATABASE_URL")
    or os.environ.get("POSTGRES_URL")
    or "gestion-mensajeria-local-secret-v1"
)
_SECRET_KEY = hashlib.sha256(_raw_secret.encode("utf-8")).hexdigest()


def create_session_token() -> str:
    """Genera un token de sesión firmado con HMAC-SHA256 y marca de tiempo."""
    issued_at = str(int(time.time()))
    nonce = secrets.token_hex(8)
    payload = f"{issued_at}.{nonce}"
    sig = hmac.new(_SECRET_KEY.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"


def verify_session_token(token: str | None) -> bool:
    """Verifica la firma y expiración del token de sesión."""
    if not token or token.count(".") != 2:
        return False
    issued_at_str, nonce, sig = token.split(".", 2)
    payload = f"{issued_at_str}.{nonce}"
    expected_sig = hmac.new(_SECRET_KEY.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected_sig):
        return False
    try:
        issued_at = int(issued_at_str)
    except ValueError:
        return False
    return (time.time() - issued_at) <= SESSION_TTL_SECONDS


def require_auth(mensajeria_session: str | None = Cookie(default=None, alias=SESSION_COOKIE_NAME)) -> bool:
    """Dependencia FastAPI que exige una sesión autenticada válida."""
    if not verify_session_token(mensajeria_session):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión no iniciada o expirada.",
        )
    return True


def verify_password(password: str, tipo: str = "login") -> bool:
    """Compara de forma segura la contraseña ingresada contra la almacenada en BD."""
    expected = db.get_app_password(tipo)
    if expected == "":
        return True
    return hmac.compare_digest(password or "", expected)


def require_tab_or_op_password(password: str | None, tipo: str):
    """Valida una contraseña operativa o de pestaña cuando está configurada."""
    expected = db.get_app_password(tipo)
    if not expected:
        return
    if not password or not hmac.compare_digest(password, expected):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Contraseña '{tipo}' incorrecta o requerida.",
        )
