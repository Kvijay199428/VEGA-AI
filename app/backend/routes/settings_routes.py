# Settings Routes
# Handles OpenRouter API key configuration and model preferences
# Supports multiple API keys with toggle and test functionality

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import logging
import json
from datetime import datetime

from database import get_connection
from utils.encryption import encrypt_data, decrypt_data

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/settings", tags=["Settings"])

# Request/Response Models
class OpenRouterSettings(BaseModel):
    api_key: str
    key_name: Optional[str] = None
    update_key_id: Optional[int] = None

class APIKeyInfo(BaseModel):
    id: int
    key_name: str
    is_active: bool
    created_at: str
    masked_key: str

class OpenRouterKeysListResponse(BaseModel):
    success: bool
    keys: List[Dict[str, Any]] = []
    message: str = ""

class OpenRouterSettingsResponse(BaseModel):
    success: bool
    message: str = ""
    has_key: bool = False
    key: Optional[Dict[str, Any]] = None

class ToggleKeyRequest(BaseModel):
    key_id: int

class ModelPreferences(BaseModel):
    enabled_models: List[str]

class ModelPreferencesResponse(BaseModel):
    success: bool
    enabled_models: List[str] = []
    message: str = ""

# Helper function to mask API key
def mask_api_key(api_key: str) -> str:
    """Mask API key for display"""
    if len(api_key) <= 12:
        return "sk-***"
    return f"{api_key[:8]}...{api_key[-4:]}"

# Endpoints
@router.get("/openrouter-keys", response_model=OpenRouterKeysListResponse)
async def get_all_openrouter_keys():
    """Get all OpenRouter API keys"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, user_id, api_key, key_name, is_active, created_at, updated_at
            FROM openrouter_settings 
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, ("default",))
        rows = cursor.fetchall()
        conn.close()
        
        keys = []
        for row in rows:
            decrypted_key = decrypt_data(row[2])
            keys.append({
                "id": row[0],
                "key_name": row[3] or f"API Key {row[0]}",
                "is_active": bool(row[4]),
                "created_at": row[5],
                "masked_key": mask_api_key(decrypted_key)
            })
        
        return OpenRouterKeysListResponse(
            success=True,
            keys=keys,
            message=f"Found {len(keys)} API key(s)"
        )
    except Exception as e:
        logger.error(f"Error getting OpenRouter keys: {e}")
        return OpenRouterKeysListResponse(
            success=False,
            keys=[],
            message=f"Error: {str(e)}"
        )

@router.get("/openrouter-keys/active", response_model=OpenRouterSettingsResponse)
async def get_active_openrouter_key():
    """Get the currently active OpenRouter key"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, api_key, key_name, created_at
            FROM openrouter_settings 
            WHERE user_id = ? AND is_active = 1
        """, ("default",))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            decrypted_key = decrypt_data(row[1])
            return OpenRouterSettingsResponse(
                success=True,
                has_key=True,
                key={
                    "id": row[0],
                    "key_name": row[2] or f"API Key {row[0]}",
                    "masked_key": mask_api_key(decrypted_key),
                    "created_at": row[3]
                },
                message="Active key retrieved"
            )
        else:
            return OpenRouterSettingsResponse(
                success=True,
                has_key=False,
                message="No active API key configured"
            )
    except Exception as e:
        logger.error(f"Error getting active key: {e}")
        return OpenRouterSettingsResponse(
            success=False,
            has_key=False,
            message=f"Error: {str(e)}"
        )

@router.post("/openrouter-keys/save", response_model=OpenRouterSettingsResponse)
async def save_openrouter_key(settings: OpenRouterSettings):
    """Save or update OpenRouter API key"""
    try:
        if not settings.api_key or len(settings.api_key) < 10:
            return OpenRouterSettingsResponse(
                success=False,
                message="Invalid API key",
                has_key=False
            )
        
        encrypted_key = encrypt_data(settings.api_key)
        now = datetime.utcnow().isoformat()
        
        conn = get_connection()
        cursor = conn.cursor()
        
        if settings.update_key_id:
            # Update existing key
            cursor.execute("""
                UPDATE openrouter_settings 
                SET api_key = ?, key_name = ?, updated_at = ?
                WHERE id = ? AND user_id = ?
            """, (encrypted_key, settings.key_name or f"API Key {settings.update_key_id}", 
                  now, settings.update_key_id, "default"))
            
            message = "API key updated successfully"
        else:
            # Check if this is the first key
            cursor.execute("SELECT COUNT(*) FROM openrouter_settings WHERE user_id = ?", ("default",))
            count = cursor.fetchone()[0]
            is_active = 1 if count == 0 else 0  # First key is active by default
            
            # Insert new key
            cursor.execute("""
                INSERT INTO openrouter_settings 
                (user_id, api_key, key_name, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, ("default", encrypted_key, settings.key_name or "New API Key", 
                  is_active, now, now))
            
            message = "API key added successfully"
        
        conn.commit()
        conn.close()
        
        return OpenRouterSettingsResponse(
            success=True,
            message=message,
            has_key=True
        )
    except Exception as e:
        logger.error(f"Error saving OpenRouter key: {e}")
        return OpenRouterSettingsResponse(
            success=False,
            message=f"Error: {str(e)}",
            has_key=False
        )

@router.post("/openrouter-keys/toggle")
async def toggle_openrouter_key(request: ToggleKeyRequest):
    """Toggle API key active status - only one key can be active at a time"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Deactivate all keys first
        cursor.execute("""
            UPDATE openrouter_settings 
            SET is_active = 0 
            WHERE user_id = ?
        """, ("default",))
        
        # Activate the selected key
        cursor.execute("""
            UPDATE openrouter_settings 
            SET is_active = 1, updated_at = ?
            WHERE id = ? AND user_id = ?
        """, (datetime.utcnow().isoformat(), request.key_id, "default"))
        
        conn.commit()
        conn.close()
        
        return {
            "success": True,
            "message": "API key activated successfully"
        }
    except Exception as e:
        logger.error(f"Error toggling key: {e}")
        return {
            "success": False,
            "message": f"Error: {str(e)}"
        }

@router.delete("/openrouter-keys/{key_id}")
async def delete_openrouter_key(key_id: int):
    """Delete a specific API key"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if this is the active key
        cursor.execute("""
            SELECT is_active FROM openrouter_settings 
            WHERE id = ? AND user_id = ?
        """, (key_id, "default"))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return {
                "success": False,
                "message": "API key not found"
            }
        
        was_active = bool(row[0])
        
        # Delete the key
        cursor.execute("""
            DELETE FROM openrouter_settings 
            WHERE id = ? AND user_id = ?
        """, (key_id, "default"))
        
        # If deleted key was active, activate another key
        if was_active:
            cursor.execute("""
                SELECT id FROM openrouter_settings 
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT 1
            """, ("default",))
            next_key = cursor.fetchone()
            
            if next_key:
                cursor.execute("""
                    UPDATE openrouter_settings 
                    SET is_active = 1 
                    WHERE id = ?
                """, (next_key[0],))
        
        conn.commit()
        conn.close()
        
        return {
            "success": True,
            "message": "API key deleted successfully"
        }
    except Exception as e:
        logger.error(f"Error deleting key: {e}")
        return {
            "success": False,
            "message": f"Error: {str(e)}"
        }


@router.post("/test-openrouter-key/{key_id}")
async def test_specific_openrouter_key(key_id: int):
    """Test a specific API key by making a request to OpenRouter"""
    try:
        import requests
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Get the specific key
        cursor.execute("""
            SELECT api_key FROM openrouter_settings 
            WHERE id = ? AND user_id = ?
        """, (key_id, "default"))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return {
                "success": False,
                "message": "API key not found"
            }
        
        # Decrypt the key
        api_key = decrypt_data(row[0])
        
        # Test the key with OpenRouter API
        try:
            response = requests.get(
                "https://openrouter.ai/api/v1/models",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "HTTP-Referer": "http://localhost:9991",
                    "X-Title": "AI Code Generator"
                },
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "message": "API key is valid and working!"
                }
            elif response.status_code == 401:
                return {
                    "success": False,
                    "message": "API key is invalid or expired"
                }
            else:
                return {
                    "success": False,
                    "message": f"Unexpected response: {response.status_code}"
                }
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "message": "Request timed out. Please check your internet connection."
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "message": f"Network error: {str(e)}"
            }
            
    except Exception as e:
        logger.error(f"Error testing key: {e}")
        return {
            "success": False,
            "message": f"Error: {str(e)}"
        }

# Legacy endpoints for backward compatibility
@router.post("/openrouter", response_model=OpenRouterSettingsResponse)
async def save_openrouter_settings_legacy(settings: OpenRouterSettings):
    """Save OpenRouter API key (legacy endpoint)"""
    return await save_openrouter_key(settings)

@router.get("/openrouter", response_model=OpenRouterSettingsResponse)
async def get_openrouter_settings_legacy():
    """Get OpenRouter settings (legacy endpoint)"""
    return await get_active_openrouter_key()

@router.post("/model-preferences", response_model=ModelPreferencesResponse)
async def save_model_preferences(preferences: ModelPreferences):
    """Save enabled model preferences"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        enabled_models_json = json.dumps(preferences.enabled_models)
        now = datetime.utcnow().isoformat()
        
        cursor.execute("""
            INSERT INTO model_preferences (user_id, enabled_models, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET 
                enabled_models = ?,
                updated_at = ?
        """, ("default", enabled_models_json, now, enabled_models_json, now))
        
        conn.commit()
        conn.close()
        
        return ModelPreferencesResponse(
            success=True,
            enabled_models=preferences.enabled_models,
            message="Model preferences saved successfully"
        )
    except Exception as e:
        logger.error(f"Error saving model preferences: {e}")
        return ModelPreferencesResponse(
            success=False,
            enabled_models=[],
            message=f"Error: {str(e)}"
        )

@router.get("/model-preferences", response_model=ModelPreferencesResponse)
async def get_model_preferences():
    """Get enabled model preferences"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT enabled_models FROM model_preferences WHERE user_id = ?", ("default",))
        row = cursor.fetchone()
        conn.close()
        
        if row and row[0]:
            enabled_models = json.loads(row[0])
        else:
            enabled_models = []
        
        return ModelPreferencesResponse(
            success=True,
            enabled_models=enabled_models,
            message="Preferences retrieved successfully"
        )
    except Exception as e:
        logger.error(f"Error getting model preferences: {e}")
        return ModelPreferencesResponse(
            success=False,
            enabled_models=[],
            message=f"Error: {str(e)}"
        )

