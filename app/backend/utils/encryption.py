# Encryption utilities
# Handles encryption and decryption of sensitive data

import os
import base64
import hashlib
from cryptography.fernet import Fernet

def get_fernet_key():
    """Generate a Fernet key from the encryption key in environment"""
    encryption_key = os.environ.get('ENCRYPTION_KEY', 'default-key-change-me')
    key = hashlib.sha256(encryption_key.encode()).digest()
    return base64.urlsafe_b64encode(key)

def encrypt_data(data: str) -> str:
    """Encrypt sensitive data"""
    f = Fernet(get_fernet_key())
    return f.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data: str) -> str:
    """Decrypt sensitive data"""
    f = Fernet(get_fernet_key())
    return f.decrypt(encrypted_data.encode()).decode()
