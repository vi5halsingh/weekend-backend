from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Union
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from app.core.config import settings

# Initialize Argon2 PasswordHasher
ph = PasswordHasher()

def get_password_hash(password: str) -> str:
    """
    Hashes a password using Argon2.
    """
    return ph.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifies a plain password against an Argon2 hash.
    """
    try:
        return ph.verify(hashed_password, plain_password)
    except VerifyMismatchError:
        return False

def create_jwt_token(
    subject: Union[str, Any], expires_delta: timedelta, token_type: str = "access"
) -> str:
    """
    Generates a encoded JWT token.
    """
    now = datetime.now(timezone.utc)
    expire = now + expires_delta
    to_encode: Dict[str, Any] = {
        "exp": expire,
        "iat": now,
        "sub": str(subject),
        "type": token_type
    }
    encoded_jwt: str = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt

def create_access_token(subject: Union[str, Any]) -> str:
    """
    Generates an access token valid for settings.ACCESS_TOKEN_EXPIRE_MINUTES.
    """
    expires: timedelta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return create_jwt_token(subject, expires, "access")

def create_refresh_token(subject: Union[str, Any]) -> str:
    """
    Generates a refresh token valid for settings.REFRESH_TOKEN_EXPIRE_DAYS.
    """
    expires: timedelta = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    return create_jwt_token(subject, expires, "refresh")

def decode_token(token: str) -> Dict[str, Any]:
    """
    Decodes and validates a JWT token. Returns empty dict on failure.
    """
    try:
        decoded_payload: Dict[str, Any] = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return decoded_payload
    except jwt.PyJWTError:
        return {}
