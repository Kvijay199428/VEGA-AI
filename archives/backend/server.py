# Complete server.py with SQLite - Essential Updated Version
# Save this as server.py (replaces existing MongoDB version)

from fastapi import FastAPI, APIRouter, HTTPException, Request
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
import json
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
from cryptography.fernet import Fernet
import base64
import hashlib
from openai import AsyncOpenAI
from database import get_connection, init_database

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize SQLite database
init_database()
logger.info("SQLite database initialized")

# Create the main app
app = FastAPI(
    title="AI Code Generator API",
    description="Backend API for AI-powered code generation",
    version="1.0.0"
)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Encryption utilities
def get_fernet_key():
    """Generate a Fernet key from the encryption key in environment"""
    encryption_key = os.environ.get('ENCRYPTION_KEY', 'default-key-change-me')
    key = hashlib.sha256(encryption_key.encode()).digest()
    return base64.urlsafe_b64encode(key)

fernet = Fernet(get_fernet_key())

def encrypt_data(data: str) -> str:
    """Encrypt sensitive data"""
    return fernet.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data: str) -> str:
    """Decrypt sensitive data"""
    return fernet.decrypt(encrypted_data.encode()).decode()

def mask_api_key(api_key: str) -> str:
    """Mask API key for display"""
    if len(api_key) < 10:
        return "***"
    return f"{api_key[:6]}...{api_key[-3:]}"

# Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

class OpenRouterKeyRequest(BaseModel):
    api_key: Optional[str] = None

class APIKeySaveRequest(BaseModel):
    api_key: str
    key_name: Optional[str] = None
    update_key_id: Optional[int] = None  # If provided, update existing key instead of creating new

class APIKeyItem(BaseModel):
    id: int
    key_name: Optional[str] = None
    masked_key: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

class OpenRouterKeyResponse(BaseModel):
    exists: bool
    masked_key: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class APIKeysListResponse(BaseModel):
    keys: List[APIKeyItem]
    active_key_id: Optional[int] = None

class APIKeyToggleRequest(BaseModel):
    key_id: int

class TestConnectionResponse(BaseModel):
    success: bool
    message: str
    model_tested: Optional[str] = None

# Basic Routes
@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_obj = StatusCheck(**input.model_dump())
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO status_checks (id, client_name, timestamp) VALUES (?, ?, ?)",
        (status_obj.id, status_obj.client_name, status_obj.timestamp.isoformat())
    )
    conn.commit()
    conn.close()
    
    return status_obj

# OpenRouter API Key Management
@api_router.post("/settings/openrouter-key", response_model=OpenRouterKeyResponse)
async def save_openrouter_key(request: OpenRouterKeyRequest):
    """Save/Update OpenRouter API key (encrypted)"""
    try:
        encrypted_key = encrypt_data(request.api_key)
        now = datetime.now(timezone.utc).isoformat()
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if key exists
        cursor.execute("SELECT id FROM openrouter_settings WHERE user_id = ?", ("default",))
        exists = cursor.fetchone()
        
        if exists:
            cursor.execute(
                "UPDATE openrouter_settings SET api_key = ?, updated_at = ? WHERE user_id = ?",
                (encrypted_key, now, "default")
            )
        else:
            cursor.execute(
                "INSERT INTO openrouter_settings (user_id, api_key, created_at, updated_at) VALUES (?, ?, ?, ?)",
                ("default", encrypted_key, now, now)
            )
        
        conn.commit()
        conn.close()
        
        return OpenRouterKeyResponse(
            exists=True,
            masked_key=mask_api_key(request.api_key),
            created_at=datetime.fromisoformat(now),
            updated_at=datetime.fromisoformat(now)
        )
    except Exception as e:
        logger.error(f"Error saving OpenRouter key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to save API key: {str(e)}")

@api_router.get("/settings/openrouter-key", response_model=OpenRouterKeyResponse)
async def get_openrouter_key():
    """Retrieve OpenRouter API key info (masked)"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT api_key, created_at, updated_at FROM openrouter_settings WHERE user_id = ?", ("default",))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return OpenRouterKeyResponse(exists=False)
        
        decrypted_key = decrypt_data(row[0])
        
        return OpenRouterKeyResponse(
            exists=True,
            masked_key=mask_api_key(decrypted_key),
            created_at=datetime.fromisoformat(row[1]),
            updated_at=datetime.fromisoformat(row[2])
        )
    except Exception as e:
        logger.error(f"Error retrieving OpenRouter key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve API key: {str(e)}")

@api_router.delete("/settings/openrouter-key")
async def delete_openrouter_key():
    """Delete the OpenRouter API key"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM openrouter_settings WHERE user_id = ?", ("default",))
        conn.commit()
        conn.close()
        
        return {"message": "API key deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting AI key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete API key: {str(e)}")


@api_router.post("/settings/test-openrouter-key", response_model=TestConnectionResponse)
async def test_openrouter_key(request: OpenRouterKeyRequest = OpenRouterKeyRequest()):
    """Test OpenRouter API key - either provided key or stored key"""
    try:
        # If no key provided in request, fetch from database
        if not request.api_key or not request.api_key.strip():
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT api_key FROM openrouter_settings WHERE user_id = ?", ("default",))
            row = cursor.fetchone()
            conn.close()
            
            if not row:
                return TestConnectionResponse(
                    success=False,
                    message="No API key found. Please save an API key first.",
                    model_tested=None
                )
            
            api_key_to_test = decrypt_data(row[0])
        else:
            api_key_to_test = request.api_key
        
        client = AsyncOpenAI(
            api_key=api_key_to_test,
            base_url="https://openrouter.ai/api/v1"
        )
        
        test_model = "meta-llama/llama-3.2-3b-instruct:free"
        
        response = await client.chat.completions.create(
            model=test_model,
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10
        )
        
        return TestConnectionResponse(
            success=True,
            message="API key is valid and working!",
            model_tested=test_model
        )
    except Exception as e:
        error_msg = str(e)
        logger.error(f"OpenRouter API test failed: {error_msg}")
        
        if "401" in error_msg or "unauthorized" in error_msg.lower():
            message = "Invalid API key. Please check your OpenRouter API key."
        elif "429" in error_msg or "rate limit" in error_msg.lower():
            message = "Rate limit exceeded. Please try again later."
        elif "404" in error_msg:
            message = "Model not found. Your API key might not have access to free models."
        else:
            message = f"Connection test failed: {error_msg}"
        
        return TestConnectionResponse(
            success=False,
            message=message,
            model_tested=test_model
        )

@api_router.post("/settings/test-openrouter-key/{key_id}", response_model=TestConnectionResponse)
async def test_specific_openrouter_key(key_id: int):
    """Test a specific OpenRouter API key by ID"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT api_key FROM openrouter_settings WHERE id = ? AND user_id = ?", 
                      (key_id, "default"))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return TestConnectionResponse(
                success=False,
                message="API key not found.",
                model_tested=None
            )
        
        api_key_to_test = decrypt_data(row[0])
        
        client = AsyncOpenAI(
            api_key=api_key_to_test,
            base_url="https://openrouter.ai/api/v1"
        )
        
        test_model = "meta-llama/llama-3.2-3b-instruct:free"
        
        response = await client.chat.completions.create(
            model=test_model,
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10
        )
        
        return TestConnectionResponse(
            success=True,
            message="API key is valid and working!",
            model_tested=test_model
        )
    except Exception as e:
        error_msg = str(e)
        logger.error(f"OpenRouter API test failed: {error_msg}")
        
        if "401" in error_msg or "unauthorized" in error_msg.lower():
            message = "Invalid API key. Please check your OpenRouter API key."
        elif "429" in error_msg or "rate limit" in error_msg.lower():
            message = "Rate limit exceeded. Please try again later."
        elif "404" in error_msg:
            message = "Model not found. Your API key might not have access to free models."
        else:
            message = f"Connection test failed: {error_msg}"
        
        return TestConnectionResponse(
            success=False,
            message=message,
            model_tested=test_model
        )


# New Multiple API Keys Management Endpoints

@api_router.get("/settings/openrouter-keys", response_model=APIKeysListResponse)
async def get_all_openrouter_keys():
    """Get all OpenRouter API keys for the user"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, key_name, api_key, is_active, created_at, updated_at 
            FROM openrouter_settings 
            WHERE user_id = ? 
            ORDER BY created_at DESC
        """, ("default",))
        rows = cursor.fetchall()
        conn.close()
        
        keys = []
        active_key_id = None
        
        for row in rows:
            decrypted_key = decrypt_data(row[2])
            masked = mask_api_key(decrypted_key)
            
            key_item = APIKeyItem(
                id=row[0],
                key_name=row[1] or f"API Key {row[0]}",
                masked_key=masked,
                is_active=bool(row[3]),
                created_at=datetime.fromisoformat(row[4]),
                updated_at=datetime.fromisoformat(row[5])
            )
            keys.append(key_item)
            
            if bool(row[3]):
                active_key_id = row[0]
        
        return APIKeysListResponse(keys=keys, active_key_id=active_key_id)
    except Exception as e:
        logger.error(f"Error retrieving API keys: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve API keys: {str(e)}")

@api_router.post("/settings/openrouter-keys/save")
async def save_or_update_openrouter_key(request: APIKeySaveRequest):
    """Save new API key or update existing one"""
    try:
        encrypted_key = encrypt_data(request.api_key)
        now = datetime.now(timezone.utc).isoformat()
        
        conn = get_connection()
        cursor = conn.cursor()
        
        if request.update_key_id:
            # Update existing key
            cursor.execute("""
                UPDATE openrouter_settings 
                SET api_key = ?, key_name = ?, updated_at = ? 
                WHERE id = ? AND user_id = ?
            """, (encrypted_key, request.key_name, now, request.update_key_id, "default"))
            
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="API key not found")
            
            key_id = request.update_key_id
            message = "API key updated successfully"
        else:
            # Check if this is the first key
            cursor.execute("SELECT COUNT(*) FROM openrouter_settings WHERE user_id = ?", ("default",))
            count = cursor.fetchone()[0]
            is_active = 1 if count == 0 else 0  # First key is automatically active
            
            # Insert new key
            key_name = request.key_name or f"API Key {count + 1}"
            cursor.execute("""
                INSERT INTO openrouter_settings 
                (user_id, api_key, key_name, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, ("default", encrypted_key, key_name, is_active, now, now))
            
            key_id = cursor.lastrowid
            message = "API key saved successfully"
        
        conn.commit()
        conn.close()
        
        return {
            "success": True,
            "message": message,
            "key_id": key_id,
            "masked_key": mask_api_key(request.api_key)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving API key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to save API key: {str(e)}")

@api_router.post("/settings/openrouter-keys/toggle")
async def toggle_openrouter_key(request: APIKeyToggleRequest):
    """Toggle API key active status - only one key can be active at a time"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if key exists
        cursor.execute("SELECT is_active FROM openrouter_settings WHERE id = ? AND user_id = ?", 
                      (request.key_id, "default"))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="API key not found")
        
        current_status = bool(row[0])
        new_status = not current_status
        
        if new_status:
            # Deactivate all other keys
            cursor.execute("UPDATE openrouter_settings SET is_active = 0 WHERE user_id = ?", ("default",))
        
        # Toggle this key
        cursor.execute("UPDATE openrouter_settings SET is_active = ? WHERE id = ? AND user_id = ?",
                      (1 if new_status else 0, request.key_id, "default"))
        
        conn.commit()
        conn.close()
        
        return {
            "success": True,
            "message": f"API key {'activated' if new_status else 'deactivated'}",
            "is_active": new_status
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error toggling API key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to toggle API key: {str(e)}")

@api_router.delete("/settings/openrouter-keys/{key_id}")
async def delete_specific_openrouter_key(key_id: int):
    """Delete a specific OpenRouter API key"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if key is active
        cursor.execute("SELECT is_active FROM openrouter_settings WHERE id = ? AND user_id = ?",
                      (key_id, "default"))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="API key not found")
        
        was_active = bool(row[0])
        
        # Delete the key
        cursor.execute("DELETE FROM openrouter_settings WHERE id = ? AND user_id = ?", 
                      (key_id, "default"))
        
        # If deleted key was active, activate the most recent remaining key
        if was_active:
            cursor.execute("""
                SELECT id FROM openrouter_settings 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT 1
            """, ("default",))
            next_key = cursor.fetchone()
            
            if next_key:
                cursor.execute("UPDATE openrouter_settings SET is_active = 1 WHERE id = ?", 
                              (next_key[0],))
        
        conn.commit()
        conn.close()
        
        return {"success": True, "message": "API key deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting API key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete API key: {str(e)}")

@api_router.get("/settings/openrouter-keys/active")
async def get_active_openrouter_key():
    """Get the currently active OpenRouter API key"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, key_name, api_key, created_at, updated_at 
            FROM openrouter_settings 
            WHERE user_id = ? AND is_active = 1 
            LIMIT 1
        """, ("default",))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return {"exists": False}
        
        decrypted_key = decrypt_data(row[2])
        
        return {
            "exists": True,
            "id": row[0],
            "key_name": row[1],
            "masked_key": mask_api_key(decrypted_key),
            "created_at": row[3],
            "updated_at": row[4]
        }
    except Exception as e:
        logger.error(f"Error retrieving active API key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve active API key: {str(e)}")

# Model Preferences & Statistics
from models_registry import OPENROUTER_FREE_MODELS, OPENROUTER_PAID_MODELS, get_all_models, get_recommended_models, get_model_by_id

# Simplified - just a list of model IDs
class ModelPreferencesUpdate(BaseModel):
    enabled_models: List[str] = Field(description="List of enabled model IDs")

class ModelPreferencesResponse(BaseModel):
    enabled_models: List[str]
    all_models: dict
    recommended_models: List[str]
    success: bool

@api_router.post("/settings/model-preferences", response_model=ModelPreferencesResponse)
async def save_model_preferences(request: ModelPreferencesUpdate):
    """Save enabled model preferences"""
    try:
        all_model_ids = [m["id"] for m in get_all_models()]
        enabled = [mid for mid in request.enabled_models if mid in all_model_ids]
        
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id FROM model_preferences WHERE user_id = ?", ("default",))
        exists = cursor.fetchone()
        
        now = datetime.now(timezone.utc).isoformat()
        enabled_json = json.dumps(enabled)
        
        if exists:
            cursor.execute(
                "UPDATE model_preferences SET enabled_models = ?, updated_at = ? WHERE user_id = ?",
                (enabled_json, now, "default")
            )
        else:
            cursor.execute(
                "INSERT INTO model_preferences (user_id, enabled_models, updated_at) VALUES (?, ?, ?)",
                ("default", enabled_json, now)
            )
        
        conn.commit()
        conn.close()
        
        return ModelPreferencesResponse(
            success=True,
            enabled_models=enabled,
            all_models={**OPENROUTER_FREE_MODELS, **OPENROUTER_PAID_MODELS},
            recommended_models=get_recommended_models()
        )
    except Exception as e:
        logger.error(f"Failed to save model preferences: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/settings/model-preferences", response_model=ModelPreferencesResponse)
async def get_model_preferences():
    """Get enabled model preferences"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT enabled_models FROM model_preferences WHERE user_id = ?", ("default",))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            enabled = json.loads(row[0])
        else:
            enabled = get_recommended_models()
        
        return ModelPreferencesResponse(
            success=True,
            enabled_models=enabled,
            all_models={**OPENROUTER_FREE_MODELS, **OPENROUTER_PAID_MODELS},
            recommended_models=get_recommended_models()
        )
    except Exception as e:
        logger.error(f"Failed to get model preferences: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/settings/model-stats")
async def get_model_stats():
    """Get model usage statistics"""
    try:
        conn = get_connection()
        cursor = cursor.execute("SELECT total_requests, model_usage, last_used FROM model_stats WHERE user_id = ?", ("default",))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return {"total_requests": 0, "model_usage": {}, "last_used": None}
        
        return {
            "total_requests": row[0],
            "model_usage": json.loads(row[1]) if row[1] else {},
            "last_used": row[2]
        }
    except Exception as e:
        logger.error(f"Failed to get model stats: {e}")
        return {"total_requests": 0, "model_usage": {}, "last_used": None}

async def record_model_usage(model: str):
    """Record that a model was successfully used"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Insert or update usage record
        cursor.execute("""
            INSERT INTO model_usage (model_id, success_count, last_success)
            VALUES (?, 1, ?)
            ON CONFLICT(model_id) DO UPDATE SET
                success_count = success_count + 1,
                last_success = ?
        """, (model, datetime.now(timezone.utc).isoformat(), datetime.now(timezone.utc).isoformat()))
        
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Failed to record model usage: {e}")

def get_fallback_models(enabled_models=None, user_model=None):
    """Get list of models to try in order, with fallback chain"""
    # If user selected a specific model, try it first
    if user_model:
        return [user_model]
    
    # If enabled models provided, use them
    if enabled_models and len(enabled_models) > 0:
        return enabled_models
    
    # Fallback to recommended models
    from config.models import get_recommended_models
    recommended = get_recommended_models()
    if recommended:
        return [m['id'] for m in recommended]
    
    # Final fallback - use a few reliable models
    return [
        "anthropic/claude-3-haiku",
        "google/gemini-flash-1.5",
        "meta-llama/llama-3.1-8b-instruct:free"
    ]

# AI Code Generation Endpoints
class GenerateQuestionsRequest(BaseModel):
    project_description: str

class GenerateQuestionsResponse(BaseModel):
    questions: List[str]
    success: bool
    message: str = ""

class GenerateCodeRequest(BaseModel):
    project_description: str
    answers: dict

class GenerateCodeResponse(BaseModel):
    files: List[dict]
    success: bool
    message: str = ""

class GenerateAnswersRequest(BaseModel):
    project_description: str
    questions: List[str]

class GenerateAnswersResponse(BaseModel):
    answers: str
    success: bool
    message: str = ""

@api_router.post("/ai/generate-answers", response_model=GenerateAnswersResponse)
async def generate_answers(request: GenerateAnswersRequest):
    """Generate comprehensive answers to the given questions with fallback"""
    try:
        # Get API key from SQLite
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT api_key FROM openrouter_settings WHERE user_id = ?", ("default",))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return GenerateAnswersResponse(
                success=False,
                answers="",
                message="Please configure your OpenRouter API key in Settings first."
            )
        
        api_key = decrypt_data(row[0])
        
        # Get enabled models from user preferences  
        cursor.execute("SELECT enabled_models FROM model_preferences WHERE user_id = ?", ("default",))
        pref_row = cursor.fetchone()
        conn.close()
        
        if pref_row and pref_row[0]:
            enabled_models = json.loads(pref_row[0])
        else:
            enabled_models = get_recommended_models()
        
        if not enabled_models:
            enabled_models = get_all_model_ids()
        
        client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1"
        )
        
        # Create numbered questions list
        questions_text = "\n".join([f"{i+1}. {q}" for i, q in enumerate(request.questions)])
        
        system_prompt = f"""You are an expert software consultant. Generate comprehensive, professional answers for these questions about: {request.project_description}

Questions:
{questions_text}

Provide detailed, best-practice answers that will help generate excellent code. Format as numbered list matching question numbers (1., 2., etc.)."""
        
        last_error = None
        models_tried = []
        
        # Try ALL enabled models until one succeeds
        for model in enabled_models:
            try:
                logger.info(f"Trying model for answers: {model}")
                
                response = await client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": "You are a helpful software consultant providing detailed answers."},
                        {"role": "user", "content": system_prompt}
                    ],
                    temperature=0.7,
                    max_tokens=1000
                )
                
                answers_text = response.choices[0].message.content.strip()
                
                await record_model_usage(model)
                
                logger.info(f"Successfully generated answers with: {model}")
                return GenerateAnswersResponse(
                    success=True,
                    answers=answers_text,
                    message=f"Answers generated successfully using {model.split('/')[-1]}"
                )
                
            except Exception as model_error:
                error_str = str(model_error)
                last_error = error_str
                models_tried.append(model)
                
                if "429" in error_str or "rate limit" in error_str.lower():
                    logger.warning(f"Model {model} is rate-limited, trying next...")
                    continue
                elif "404" in error_str:
                    logger.warning(f"Model {model} not found, trying next...")
                    continue
                else:
                    logger.error(f"Model {model} failed with: {error_str}")
                    continue
        
        # All models failed
        logger.error(f"ALL {len(models_tried)} models failed for answers")
        return GenerateAnswersResponse(
            success=False,
            answers="",
            message=f"All {len(enabled_models)} enabled models are currently unavailable. Please try again in a few moments or enable more models in Settings."
        )
        
    except Exception as e:
        logger.error(f"Failed to generate answers: {e}")
        return GenerateAnswersResponse(
            success=False,
            answers="",
            message=f"Error: {str(e)}"
        )

# Alias for auto-answer functionality
@api_router.post("/ai/auto-answer", response_model=GenerateAnswersResponse)
async def auto_answer(request: GenerateAnswersRequest):
    """Auto-generate answers to questions - alias for generate_answers"""
    return await generate_answers(request)

@api_router.post("/ai/generate-questions", response_model=GenerateQuestionsResponse)
async def generate_questions(request: GenerateQuestionsRequest):
    """Generate clarifying questions with automatic model fallback"""
    try:
        # Get API key from SQLite
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT api_key FROM openrouter_settings WHERE user_id = ?", ("default",))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return GenerateQuestionsResponse(
                success=False,
                questions=[],
                message="Please configure your OpenRouter API key in Settings first."
            )
        
        api_key = decrypt_data(row[0])
        
        # Get enabled models from user preferences
        cursor.execute("SELECT enabled_models FROM model_preferences WHERE user_id = ?", ("default",))
        enabled_row = cursor.fetchone()
        conn.close()
        
        enabled_models = None
        if enabled_row and enabled_row[0]:
            try:
                enabled_models = json.loads(enabled_row[0])
            except:
                pass
        
        # Get user-selected model from request (if any)
        user_model = getattr(request, 'model', None)
        
        # Get fallback chain based on preferences
        models_to_try = get_fallback_models(enabled_models, user_model)
        
        if not models_to_try:
            return GenerateQuestionsResponse(
                success=False,
                questions=[],
                message="No models available. Please enable models in Settings."
            )
        
        # Try each model in order
        last_error = None
        for model in models_to_try:
            try:
                logger.info(f"Attempting with model: {model}")
                
                system_prompt = """You are a helpful assistant that generates clarifying questions for software projects.
Generate 5-7 specific questions that will help understand the project requirements better.
Return ONLY a JSON array of question strings, nothing else. Example: ["Question 1?", "Question 2?"]"""

                response = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "http://localhost:9991",
                        "X-Title": "AI Code Generator"
                    },
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": f"Project description: {request.project_description}"}
                        ]
                    },
                    timeout=60
                )
                
                response.raise_for_status()
                result = response.json()
                
                questions_text = result['choices'][0]['message']['content'].strip()
                
                # Try to parse as JSON array
                try:
                    questions = json.loads(questions_text)
                    # If it's a stringified JSON array (nested), parse again
                    if isinstance(questions, list) and len(questions) > 0 and isinstance(questions[0], str):
                        # Check if first element looks like JSON
                        if questions[0].startswith('['):
                            questions = json.loads(questions[0])
                except:
                    # Fallback to line-by-line parsing
                    questions = [q.strip() for q in questions_text.split('\n') if q.strip() and len(q) > 10]
                    questions = [q.lstrip('0123456789.-) "[]') for q in questions]
                
                # Clean up questions - remove quotes and numbering
                cleaned_questions = []
                for q in questions:
                    if isinstance(q, str):
                        q = q.strip().strip('"').strip()
                        # Remove leading numbers like "1. "
                        q = q.lstrip('0123456789.-) ')
                        if len(q) > 10:
                            cleaned_questions.append(q)
                
                await record_model_usage(model)
                
                logger.info(f"Successfully used model: {model}")
                return GenerateQuestionsResponse(
                    success=True,
                    questions=cleaned_questions[:7],
                    message=f"Questions generated successfully using {model.split('/')[-1]}",
                    session_id=str(uuid.uuid4())
                )
                
            except Exception as model_error:
                error_str = str(model_error)
                last_error = error_str
                models_tried.append(model)
                
                # Check if it's a rate limit error
                if "429" in error_str or "rate limit" in error_str.lower():
                    logger.warning(f"Model {model} is rate-limited, trying next...")
                    continue
                elif "404" in error_str:
                    logger.warning(f"Model {model} not found, trying next...")
                    continue
                else:
                    # Other errors, might be temporary
                    logger.error(f"Model {model} failed with: {error_str}")
                    continue
        
        # All models failed
        logger.error(f"ALL {len(models_tried)} models failed. Models tried: {models_tried}")
        return GenerateQuestionsResponse(
            success=False,
            questions=[],
            message=f"All models failed. Last error: {last_error}"
        )
        
    except Exception as e:
        logger.error(f"Error generating questions: {e}")
        return GenerateQuestionsResponse(
            success=False,
            questions=[],
            message=f"Error: {str(e)}"
        )

# Alias endpoint for backward compatibility with frontend
@api_router.post("/ai/analyze-project", response_model=GenerateQuestionsResponse)
async def analyze_project(request: GenerateQuestionsRequest):
    """Alias for generate_questions endpoint - analyzes project description and generates questions"""
    return await generate_questions(request)

@api_router.post("/ai/generate-code", response_model=GenerateCodeResponse)
async def generate_code(request: GenerateCodeRequest):
    """Generate code files with automatic model fallback"""
    try:
        # Get API key
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT api_key FROM openrouter_settings WHERE user_id = ?", ("default",))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return GenerateCodeResponse(
                success=False,
                files=[],
                message="Please configure your OpenRouter API key in Settings first."
            )
        
        api_key = decrypt_data(row[0])
        
        # Get enabled models
        cursor.execute("SELECT enabled_models FROM model_preferences WHERE user_id = ?", ("default",))
        pref_row = cursor.fetchone()
        conn.close()
        
        if pref_row:
            enabled_models = json.loads(pref_row[0])
        else:
            enabled_models = get_recommended_models()
        
        # Preferred models for code generation (verified working)
        preferred_models = [
            "meta-llama/llama-3.2-3b-instruct:free",
            "google/gemma-2-9b-it:free",
            "qwen/qwen-2-7b-instruct:free",
            "mistralai/mistral-7b-instruct:free",
            "meta-llama/llama-3.2-1b-instruct:free"
        ]
        
        # Filter to only enabled models
        models_to_try = [m for m in preferred_models if m in enabled_models]
        if not models_to_try:
            models_to_try = enabled_models[:3] if enabled_models else preferred_models[:3]
        
        client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1"
        )
        
        context = f"Project: {request.project_description}\\n\\nRequirements:\\n"
        for key, value in request.answers.items():
            context += f"- {key}: {value}\\n"
        
        system_prompt = """Generate code as JSON array with filename, content, language fields. Return ONLY valid JSON."""
        
        last_error = None
        
        # Try each model until one succeeds
        for model in models_to_try:
            try:
                logger.info(f"Trying model for code generation: {model}")
                
                response = await client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": context}
                    ],
                    temperature=0.7,
                    max_tokens=4000
                )
                
                code_text = response.choices[0].message.content.strip()
                
                if code_text.startswith('```'):
                    code_text = code_text.split('```json')[1].split('```')[0] if '```json' in code_text else code_text.split('```')[1].split('```')[0]
                
                files = json.loads(code_text)
                
                await record_model_usage(model)
                
                logger.info(f"Successfully used model for code: {model}")
                return GenerateCodeResponse(
                    success=True,
                    files=files,
                    message=f"Code generated successfully using {model.split('/')[-1]}"
                )
                
            except Exception as model_error:
                error_str = str(model_error)
                last_error = error_str
                models_tried.append(model)
                
                if "429" in error_str or "rate limit" in error_str.lower():
                    logger.warning(f"Model {model} is rate-limited, trying next...")
                    continue
                elif "404" in error_str:
                    logger.warning(f"Model {model} not found, trying next...")
                    continue
                else:
                    logger.error(f"Model {model} failed with: {error_str}")
                    continue
        
        # All models failed
        logger.error(f"ALL {len(models_tried)} models failed for code generation")
        return GenerateCodeResponse(
            success=False,
            files=[],
            message=f"All {len(enabled_models)} enabled models are currently unavailable. Please try again in a few moments or enable more models in Settings."
        )
        
    except Exception as e:
        logger.error(f"Failed to generate code: {e}")
        return GenerateCodeResponse(
            success=False,
            files=[],
            message=f"Error: {str(e)}"
        )

# ===================================================================
# LOCAL SERVER MANAGEMENT ENDPOINTS
# ===================================================================

from services.local_server_router import get_router
import asyncio

class LocalServerRequest(BaseModel):
    name: str
    url: str
    type: str
    description: Optional[str] = ""

class LocalGenerateRequest(BaseModel):
    server_id: str
    model_id: str
    prompt: str
    stream: Optional[bool] = False

@api_router.post("/local-servers")
async def register_local_server(request: LocalServerRequest):
    """Register a new local LLM server"""
    try:
        router = get_router()
        server = router.register_server(
            name=request.name,
            url=request.url,
            server_type=request.type,
            description=request.description
        )
        return {
            "success": True,
            "server": server
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error registering server: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/local-servers")
async def get_local_servers():
    """Get all registered local servers"""
    try:
        router = get_router()
        servers = router.get_all_servers()
        return {
            "success": True,
            "servers": servers
        }
    except Exception as e:
        logger.error(f"Error getting servers: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.delete("/local-servers/{server_id}")
async def delete_local_server(server_id: str):
    """Delete a local server"""
    try:
        router = get_router()
        success = router.delete_server(server_id)
        if success:
            return {"success": True, "message": "Server deleted"}
        else:
            raise HTTPException(status_code=404, detail="Server not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting server: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/local-servers/{server_id}/test")
async def test_local_server(server_id: str):
    """Test connection to a local server"""
    try:
        router = get_router()
        result = await router.test_connection(server_id)
        return result
    except Exception as e:
        logger.error(f"Error testing server: {e}")
        return {
            "status": "error",
            "message": str(e)
        }

@api_router.post("/local-servers/{server_id}/detect")
async def detect_local_models(server_id: str):
    """Detect all models on a local server"""
    try:
        router = get_router()
        result = await router.detect_models(server_id)
        
        if result['status'] == 'success':
            # Add registered models info to help UI show which are already registered
            all_registered = router.get_all_registered_models()
            result['registeredModels'] = all_registered
        
        return result
    except Exception as e:
        logger.error(f"Error detecting models: {e}")
        return {
            "status": "error",
            "message": str(e)
        }

@api_router.post("/local-servers/{server_id}/register-models")
async def register_server_models(server_id: str, request: Request):
    """Register selected models for a server"""
    try:
        data = await request.json()
        model_ids = data.get('model_ids', [])
        
        router = get_router()
        success = router.register_models(server_id, model_ids)
        
        if success:
            return {"success": True, "message": f"Registered {len(model_ids)} models"}
        else:
            raise HTTPException(status_code=404, detail="Server not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error registering models: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/local-servers/{server_id}/toggle-model")
async def toggle_server_model(server_id: str, request: Request):
    """Toggle a model's enabled/disabled state"""
    try:
        data = await request.json()
        model_id = data.get('model_id')
        enabled = data.get('enabled', True)
        
        router = get_router()
        success = router.toggle_model(server_id, model_id, enabled)
        
        if success:
            return {"success": True, "message": f"Model {'enabled' if enabled else 'disabled'}"}
        else:
            raise HTTPException(status_code=404, detail="Server not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error toggling model: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/local-generate")
async def local_generate(request: LocalGenerateRequest):
    """Generate response using a local model"""
    try:
        router = get_router()
        result = await router.generate(
            server_id=request.server_id,
            model_id=request.model_id,
            prompt=request.prompt,
            stream=request.stream
        )
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating with local model: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ===================================================================

# Include router
app.include_router(api_router)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Make server directly executable
if __name__ == "__main__":
    import uvicorn
    
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "9991"))
    
    logger.info(f"Starting AI Code Generator Backend Server...")
    logger.info(f"Server will run on http://{host}:{port}")
    logger.info(f"API Documentation: http://{host}:{port}/docs")
    
    uvicorn.run(
        "server:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
