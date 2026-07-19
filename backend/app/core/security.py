from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import uuid4

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config.settings import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verificar_password(password_plano: str, password_hash: str) -> bool:
    return pwd_context.verify(password_plano, password_hash)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def crear_token(data: dict[str, Any], expires_minutes: int | None = None, *, token_type: str = "access", jti: str | None = None) -> str:
    payload = data.copy()
    minutos = expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES
    payload.update(
        {
            "exp": datetime.now(timezone.utc) + timedelta(minutes=minutos),
            "iat": datetime.now(timezone.utc),
            "type": token_type,
            "jti": jti or str(uuid4()),
        }
    )
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decodificar_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except JWTError as exc:
        raise ValueError("Token inválido o expirado") from exc
