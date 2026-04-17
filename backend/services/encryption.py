from cryptography.fernet import Fernet

from ..config import settings


def encrypt_url(url: str) -> str:
    """Encrypt a developer endpoint URL using Fernet symmetric encryption."""
    return Fernet(settings.encryption_key.encode()).encrypt(url.encode()).decode()


def decrypt_url(encrypted: str) -> str:
    """Decrypt a previously encrypted endpoint URL."""
    return Fernet(settings.encryption_key.encode()).decrypt(encrypted.encode()).decode()
