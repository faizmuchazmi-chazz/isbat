import secrets
import re
import hmac
import hashlib
import base64
import os
from datetime import datetime, timedelta
from fastapi import HTTPException, Request, status
from app.config import settings

NIK_PATTERN = re.compile(r"^[0-9]{16}$")
SESSION_COOKIE_NAME = "itsbat_admin_session"
SESSION_MAX_AGE_SECONDS = 60 * 60 * 8
PASSWORD_ITERATIONS = 210000


def _sign(value: str) -> str:
    signature = hmac.new(
        settings.SECRET_KEY.encode("utf-8"),
        value.encode("utf-8"),
        hashlib.sha256
    ).digest()
    return base64.urlsafe_b64encode(signature).decode("utf-8")


def create_admin_session(username: str) -> str:
    expires_at = int((datetime.utcnow() + timedelta(seconds=SESSION_MAX_AGE_SECONDS)).timestamp())
    payload = f"{username}|{expires_at}"
    signature = _sign(payload)
    token = f"{payload}|{signature}"
    return base64.urlsafe_b64encode(token.encode("utf-8")).decode("utf-8")


def verify_admin_session(token: str):
    if not token:
        return None

    try:
        decoded = base64.urlsafe_b64decode(token.encode("utf-8")).decode("utf-8")
        username, expires_at, signature = decoded.rsplit("|", 2)
        payload = f"{username}|{expires_at}"

        expected_signature = _sign(payload)
        if not hmac.compare_digest(signature, expected_signature):
            return None

        if int(expires_at) < int(datetime.utcnow().timestamp()):
            return None

        return username
    except Exception:
        return None


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS
    )
    salt_b64 = base64.urlsafe_b64encode(salt).decode("utf-8")
    hash_b64 = base64.urlsafe_b64encode(password_hash).decode("utf-8")
    return f"pbkdf2_sha256${PASSWORD_ITERATIONS}${salt_b64}${hash_b64}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations, salt_b64, hash_b64 = stored_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False

        salt = base64.urlsafe_b64decode(salt_b64.encode("utf-8"))
        expected_hash = base64.urlsafe_b64decode(hash_b64.encode("utf-8"))

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            int(iterations)
        )
        return hmac.compare_digest(password_hash, expected_hash)
    except Exception:
        return False


def require_admin(request: Request):
    token = request.cookies.get(SESSION_COOKIE_NAME)
    username = verify_admin_session(token)

    if not username:
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER,
            detail="Login diperlukan.",
            headers={"Location": "/login"}
        )

    return username


def clean_text(value: str, max_len: int = 500) -> str:
    value = (value or "").strip()
    if len(value) > max_len:
        raise HTTPException(status_code=400, detail="Input terlalu panjang.")
    return value


def validate_nik(nik: str) -> str:
    nik = (nik or "").strip()
    if not NIK_PATTERN.match(nik):
        raise HTTPException(status_code=400, detail="NIK wajib 16 digit angka.")
    return nik


def client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
