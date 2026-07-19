from datetime import datetime, timedelta
from typing import Optional

"""Compatibilidad legado. La implementación oficial vive en app.core.security."""
from app.core.security import crear_token, decodificar_token, hash_password, verificar_password

# ===================================================
# CONFIGURACIÓN JWT
# ===================================================

SECRET_KEY = None

# ===================================================
# BCRYPT
# ===================================================

pwd_context = None

# ===================================================
# PASSWORD
# ===================================================

def hash_password(password: str) -> str:
    from app.core.security import hash_password as _hash
    return _hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    return verificar_password(plain_password, hashed_password)

# ===================================================
# JWT
# ===================================================

def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None,
):

    minutes = int(expires_delta.total_seconds() / 60) if expires_delta else None
    return crear_token(data, minutes)


def decode_access_token(token: str):

    try: return decodificar_token(token)
    except ValueError: return None
