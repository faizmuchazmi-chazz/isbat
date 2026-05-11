import base64
import hashlib
from cryptography.fernet import Fernet
from app.config import settings


def _get_fernet():
    key = settings.ENCRYPTION_KEY

    if key == "ganti-dengan-fernet-key":
        if settings.APP_ENV == "production":
            raise RuntimeError("ENCRYPTION_KEY wajib diganti di production.")
        # Dev key stabil untuk uji coba lokal saja.
        digest = hashlib.sha256(b"dev-only-itsbat-key").digest()
        key = base64.urlsafe_b64encode(digest).decode()

    return Fernet(key.encode())


def encrypt_text(value: str) -> str:
    if value is None:
        value = ""
    return _get_fernet().encrypt(value.encode("utf-8")).decode("utf-8")


def decrypt_text(value: str) -> str:
    if not value:
        return ""
    return _get_fernet().decrypt(value.encode("utf-8")).decode("utf-8")
