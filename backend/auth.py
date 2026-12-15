import os
import jwt
from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone

ph = PasswordHash.recommended()

def get_password_hash(plain_password: str) -> str:
# creates argon2 hash with salt already in it
    return ph.hash(plain_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
# compares user imput with stored password
    return ph.verify(plain_password, hashed_password)

def create_access_token(username: str, role: str) -> str:
# creates JWT for session
    secret_key = os.getenv("SECRET_KEY")
    if not secret_key:
        raise RuntimeError("SECRET_KEY nicht gesetzt")
    expires_at = datetime.now(timezone.utc) + timedelta(hours=10)
    payload = {"sub": username, "role": role, "exp": expires_at}
    return jwt.encode(payload, secret_key, algorithm="HS256")