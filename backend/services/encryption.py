"""Encryption service for private data using AES-256-GCM"""
import os
import base64
import logging
from typing import Tuple, Optional
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

logger = logging.getLogger(__name__)

# Global encryption key (loaded from config)
_encryption_key: Optional[bytes] = None
_key_version: int = 1


def init_encryption(config) -> None:
    """Initialize encryption with key from config"""
    global _encryption_key, _key_version
    
    key_b64 = getattr(config, 'ENCRYPTION_KEY', None)
    if not key_b64:
        # Generate a random key for development (NOT for production!)
        _encryption_key = os.urandom(32)
        logger.warning("No ENCRYPTION_KEY in config, generated random key (DEVELOPMENT ONLY)")
    else:
        try:
            _encryption_key = base64.b64decode(key_b64)
            if len(_encryption_key) != 32:
                raise ValueError("Encryption key must be 32 bytes (base64 encoded)")
        except Exception as e:
            logger.error(f"Invalid ENCRYPTION_KEY: {e}")
            raise ValueError("ENCRYPTION_KEY must be base64-encoded 32-byte key")
    
    _key_version = getattr(config, 'ENCRYPTION_KEY_VERSION', 1)
    logger.info(f"Encryption initialized (key version: {_key_version})")


def get_key_version() -> int:
    """Get current encryption key version"""
    return _key_version


def encrypt(data: str) -> Tuple[bytes, bytes]:
    """
    Encrypt string data using AES-256-GCM
    
    Returns:
        Tuple of (encrypted_payload, nonce)
    """
    if _encryption_key is None:
        raise RuntimeError("Encryption not initialized. Call init_encryption() first.")
    
    # Generate fresh 12-byte nonce for each encryption
    nonce = os.urandom(12)
    aesgcm = AESGCM(_encryption_key)
    ciphertext = aesgcm.encrypt(nonce, data.encode('utf-8'), None)
    return ciphertext, nonce


def decrypt(encrypted_payload: bytes, nonce: bytes) -> str:
    """
    Decrypt data using AES-256-GCM
    
    Args:
        encrypted_payload: The encrypted data (includes auth tag)
        nonce: The 12-byte nonce used during encryption
        
    Returns:
        Decrypted string
    """
    if _encryption_key is None:
        raise RuntimeError("Encryption not initialized. Call init_encryption() first.")
    
    aesgcm = AESGCM(_encryption_key)
    plaintext = aesgcm.decrypt(nonce, encrypted_payload, None)
    return plaintext.decode('utf-8')


def encrypt_dict(data: dict) -> Tuple[bytes, bytes]:
    """Encrypt a dictionary as JSON"""
    import json
    return encrypt(json.dumps(data))


def decrypt_dict(encrypted_payload: bytes, nonce: bytes) -> dict:
    """Decrypt to dictionary"""
    import json
    return json.loads(decrypt(encrypted_payload, nonce))