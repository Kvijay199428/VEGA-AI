"""
Utility functions for the AI Code Generator backend
"""
import os
from motor.motor_asyncio import AsyncIOMotorClient
from cryptography.fernet import Fernet
import base64
import hashlib
from typing import Optional


def get_fernet_key():
    """Generate a Fernet key from the encryption key in environment"""
    encryption_key = os.environ.get('ENCRYPTION_KEY', 'default-key-change-me')
    # Create a consistent 32-byte key from the encryption key
    key = hashlib.sha256(encryption_key.encode()).digest()
    return base64.urlsafe_b64encode(key)


def decrypt_data(encrypted_data: str) -> str:
    """Decrypt sensitive data"""
    fernet = Fernet(get_fernet_key())
    return fernet.decrypt(encrypted_data.encode()).decode()


async def get_openrouter_api_key(db) -> Optional[str]:
    """
    Retrieve and decrypt the OpenRouter API key from the database.
    Returns None if no key is configured.
    
    Usage:
        from motor.motor_asyncio import AsyncIOMotorClient
        client = AsyncIOMotorClient(mongo_url)
        db = client[db_name]
        api_key = await get_openrouter_api_key(db)
    """
    try:
        setting = await db.settings.find_one({"setting_type": "openrouter_key"})
        
        if not setting:
            return None
        
        # Decrypt and return the API key
        decrypted_key = decrypt_data(setting['encrypted_value'])
        return decrypted_key
    except Exception as e:
        print(f"Error retrieving OpenRouter API key: {str(e)}")
        return None


async def validate_openrouter_key_exists(db) -> bool:
    """
    Check if an OpenRouter API key is configured.
    Returns True if key exists, False otherwise.
    """
    setting = await db.settings.find_one({"setting_type": "openrouter_key"})
    return setting is not None