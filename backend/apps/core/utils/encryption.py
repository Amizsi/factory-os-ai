"""
Encryption utilities for sensitive data (secrets, tokens, API keys).
Uses Fernet symmetric encryption.
"""

from cryptography.fernet import Fernet
from django.conf import settings


def get_cipher():
    """Get a Fernet cipher instance using the project secret key."""
    key = settings.SECRET_KEY[:32].encode().ljust(32, b'0')  # 32 bytes for Fernet
    import base64
    key = base64.urlsafe_b64encode(key)
    return Fernet(key)


def encrypt_value(plain_text: str) -> str:
    """Encrypt a string value."""
    cipher = get_cipher()
    return cipher.encrypt(plain_text.encode()).decode()


def decrypt_value(encrypted_text: str) -> str:
    """Decrypt a string value."""
    cipher = get_cipher()
    return cipher.decrypt(encrypted_text.encode()).decode()


def mask_value(value: str, visible_chars: int = 4) -> str:
    """Mask a sensitive value for display (e.g., API key)."""
    if len(value) <= visible_chars:
        return '*' * len(value)
    return value[:visible_chars] + '*' * (len(value) - visible_chars)
