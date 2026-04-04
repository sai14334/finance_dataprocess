import hashlib
import secrets
from datetime import datetime, timedelta


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return hash_password(plain_password) == hashed_password


# In-memory token store for assignment simplicity.
TOKENS: dict[str, dict[str, int | datetime]] = {}
TOKEN_TTL_HOURS = 12


def issue_token(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    TOKENS[token] = {
        "user_id": user_id,
        "expires_at": datetime.utcnow() + timedelta(hours=TOKEN_TTL_HOURS),
    }
    return token


def get_user_id_from_token(token: str) -> int | None:
    token_data = TOKENS.get(token)
    if token_data is None:
        return None
    if datetime.utcnow() > token_data["expires_at"]:
        TOKENS.pop(token, None)
        return None
    return int(token_data["user_id"])
