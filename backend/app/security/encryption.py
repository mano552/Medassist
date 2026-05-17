"""
AES-256 Encryption for sensitive patient data (PHI).
Used to encrypt fields like medical_history, allergies, address.
"""
import os
import base64
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Derive a 32-byte AES key from the SECRET_KEY env var
_RAW_KEY = os.getenv("SECRET_KEY", "medassist-super-secret-key-2025-change-this-in-production")
AES_KEY = hashlib.sha256(_RAW_KEY.encode()).digest()   # always 32 bytes


def encrypt_field(plaintext: str) -> str:
    """Encrypt a string field with AES-256-CBC. Returns base64-encoded iv:ciphertext."""
    if not plaintext:
        return plaintext
    iv = os.urandom(16)
    padded = _pad(plaintext.encode())
    cipher = Cipher(algorithms.AES(AES_KEY), modes.CBC(iv), backend=default_backend())
    enc = cipher.encryptor()
    ct = enc.update(padded) + enc.finalize()
    return base64.b64encode(iv + ct).decode()


def decrypt_field(token: str) -> str:
    """Decrypt an AES-256-CBC encrypted field."""
    if not token:
        return token
    try:
        raw = base64.b64decode(token.encode())
        iv, ct = raw[:16], raw[16:]
        cipher = Cipher(algorithms.AES(AES_KEY), modes.CBC(iv), backend=default_backend())
        dec = cipher.decryptor()
        padded = dec.update(ct) + dec.finalize()
        return _unpad(padded).decode()
    except Exception:
        # If decryption fails (e.g. plain text stored before encryption), return as-is
        return token


def _pad(data: bytes) -> bytes:
    pad_len = 16 - (len(data) % 16)
    return data + bytes([pad_len] * pad_len)


def _unpad(data: bytes) -> bytes:
    pad_len = data[-1]
    return data[:-pad_len]
