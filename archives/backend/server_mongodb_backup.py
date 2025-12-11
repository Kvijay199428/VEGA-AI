from fastapi import FastAPI, APIRouter, HTTPException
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

#Create the main app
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
    # Create a consistent 32-byte key from the encryption key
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
    """Mask API key for display (show first 6 and last 3 characters)"""
    if len(api_key) <= 10:
        return "***"
    return f"{api_key[:6]}...{api_key[-3:]}"

# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

class OpenRouterKeyRequest(BaseModel):
    api_key: str

class OpenRouterKeyResponse(BaseModel):
    exists: bool
    masked_key: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class TestConnectionResponse(BaseModel):
    success: bool
    message: str
    model_tested: Optional[str] = None

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks


# Settings endpoints for OpenRouter API key management
@api_router.post("/settings/openrouter-key", response_model=OpenRouterKeyResponse)
async def save_openrouter_key(request: OpenRouterKeyRequest):
    """Save or update the OpenRouter API key"""
    try:
        # Validate API key format (basic check)
        if not request.api_key or len(request.api_key) < 10:
            raise HTTPException(status_code=400, detail="Invalid API key format")
        
        # Encrypt the API key
        encrypted_key = encrypt_data(request.api_key)
        
        # Check if key already exists
        existing = await db.settings.find_one({"setting_type": "openrouter_key"})
        
        now = datetime.now(timezone.utc)
        
        if existing:
            # Update existing key
            await db.settings.update_one(
                {"setting_type": "openrouter_key"},
                {
                    "$set": {
                        "encrypted_value": encrypted_key,
                        "updated_at": now.isoformat()
                    }
                }
            )
            created_at = datetime.fromisoformat(existing['created_at'])
        else:
            # Create new key
            await db.settings.insert_one({
                "setting_type": "openrouter_key",
                "encrypted_value": encrypted_key,
                "created_at": now.isoformat(),
                "updated_at": now.isoformat()
            })
            created_at = now
        
        return OpenRouterKeyResponse(
            exists=True,
            masked_key=mask_api_key(request.api_key),
            created_at=created_at,
            updated_at=now
        )
    except Exception as e:
        logger.error(f"Error saving OpenRouter key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to save API key: {str(e)}")

@api_router.get("/settings/openrouter-key", response_model=OpenRouterKeyResponse)
async def get_openrouter_key():
    """Get the OpenRouter API key (returns masked version)"""
    try:
        setting = await db.settings.find_one({"setting_type": "openrouter_key"})
        
        if not setting:
            return OpenRouterKeyResponse(exists=False)
        
        # Decrypt to mask it properly
        decrypted_key = decrypt_data(setting['encrypted_value'])
        
        return OpenRouterKeyResponse(
            exists=True,
            masked_key=mask_api_key(decrypted_key),
            created_at=datetime.fromisoformat(setting['created_at']),
            updated_at=datetime.fromisoformat(setting['updated_at'])
        )
    except Exception as e:
        logger.error(f"Error retrieving OpenRouter key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve API key: {str(e)}")

@api_router.delete("/settings/openrouter-key")
async def delete_openrouter_key():
    """Delete the OpenRouter API key"""
    try:
        result = await db.settings.delete_one({"setting_type": "openrouter_key"})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="API key not found")
        
        return {"message": "API key deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting OpenRouter key: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete API key: {str(e)}")

@api_router.post("/settings/test-openrouter-key", response_model=TestConnectionResponse)
async def test_openrouter_key(request: OpenRouterKeyRequest):
    """Test the OpenRouter API key by making a simple API call"""
    try:
        # Initialize OpenAI client with OpenRouter base URL
        client = AsyncOpenAI(
            api_key=request.api_key,
            base_url="https://openrouter.ai/api/v1"
        )
        
        # Make a simple test call with a free model
        test_model = "meta-llama/llama-3.2-3b-instruct:free"
        response = await client.chat.completions.create(
            model=test_model,
            messages=[
                {"role": "user", "content": "Say hello"}
            ],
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
        
        # Parse error to provide helpful message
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

# Model Preferences & Statistics
from models_registry import OPENROUTER_MODELS, get_all_models, get_recommended_models, get_model_by_id

class ModelPreferencesRequest(BaseModel):
    enabled_models: List[str]

class ModelPreferencesResponse(BaseModel):
    enabled_models: List[str]
    all_models: dict
    recommended_models: List[str]
    success: bool

class ModelUsageStats(BaseModel):
    total_requests: int
    model_usage: dict  # {model_id: count}
    last_used: Optional[datetime] = None

@api_router.post("/settings/model-preferences", response_model=ModelPreferencesResponse)
async def save_model_preferences(request: ModelPreferencesRequest):
    """Save enabled model preferences"""
    try:
        # Validate all model IDs exist
        all_model_ids = [m["id"] for m in get_all_models()]
        invalid_ids = [mid for mid in request.enabled_models if mid not in all_model_ids]
        
        if invalid_ids:
            logger.warning(f"Invalid model IDs filtered out: {invalid_ids}")
            request.enabled_models = [mid for mid in request.enabled_models if mid in all_model_ids]
        
        # Save to database
        preferences = {
            "user_id": "default",
            "enabled_models": request.enabled_models,
            "updated_at": datetime.now(timezone.utc)
        }
        
        await db.model_preferences.update_one(
            {"user_id": "default"},
            {"$set": preferences},
            upsert=True
        )
        
        return ModelPreferencesResponse(
            success=True,
            enabled_models=request.enabled_models,
            all_models=OPENROUTER_MODELS,
            recommended_models=get_recommended_models()
        )
    except Exception as e:
        logger.error(f"Failed to save model preferences: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/settings/model-preferences", response_model=ModelPreferencesResponse)
async def get_model_preferences():
    """Get enabled model preferences"""
    try:
        # Fetch from database
        prefs = await db.model_preferences.find_one({"user_id": "default"})
        
        if prefs:
            enabled = prefs.get("enabled_models", get_recommended_models())
        else:
            # Default to recommended models
            enabled = get_recommended_models()
        
        return ModelPreferencesResponse(
            success=True,
            enabled_models=enabled,
            all_models=OPENROUTER_MODELS,
            recommended_models=get_recommended_models()
        )
    except Exception as e:
        logger.error(f"Failed to get model preferences: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/settings/model-stats")
async def get_model_stats():
    """Get model usage statistics"""
    try:
        stats = await db.model_stats.find_one({"user_id": "default"})
        
        if not stats:
            return {
                "total_requests": 0,
                "model_usage": {},
                "last_used": None
            }
        
        return {
            "total_requests": stats.get("total_requests", 0),
            "model_usage": stats.get("model_usage", {}),
            "last_used": stats.get("last_used")
        }
    except Exception as e:
        logger.error(f"Failed to get model stats: {e}")
        return {"total_requests": 0, "model_usage": {}, "last_used": None}

async def record_model_usage(model_id: str):
    """Record usage of a model for statistics"""
    try:
        await db.model_stats.update_one(
            {"user_id": "default"},
            {
                "$inc": {
                    f"model_usage.{model_id.replace('/', '_')}": 1,
                    "total_requests": 1
                },
                "$set": {
                    "last_used": datetime.now(timezone.utc)
                }
            },
            upsert=True
        )
    except Exception as e:
        logger.warning(f"Failed to record model usage: {e}")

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

@api_router.post("/ai/generate-questions", response_model=GenerateQuestionsResponse)
async def generate_questions(request: GenerateQuestionsRequest):
    """
    Generate clarifying questions based on project description using OpenRouter AI
    """
    try:
        # Get API key from database
        settings = await db.openrouter_settings.find_one({"user_id": "default"})
        if not settings or not settings.get("api_key"):
            return GenerateQuestionsResponse(
                success=False,
                questions=[],
                message="Please configure your OpenRouter API key in Settings first."
            )
        
        api_key = decrypt_data(settings["api_key"])
        
        # Initialize OpenRouter client
        from openai import AsyncOpenAI
        client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1"
        )
        
        # Use a free model to generate questions
        model = "meta-llama/llama-3.2-3b-instruct:free"
        
        system_prompt = """You are an expert software architect. Based on the project description, 
generate 5-7 specific technical questions that will help clarify requirements and make better 
architecture decisions. Focus on:
- Technology stack preferences
- Scale and performance requirements  
- Security and authentication needs
- Integration requirements
- Deployment preferences

Return ONLY a JSON array of question strings, nothing else."""
        
        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Project: {request.project_description}"}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        # Parse response
        import json
        questions_text = response.choices[0].message.content.strip()
        
        # Try to parse as JSON array
        try:
            questions = json.loads(questions_text)
        except:
            # If not valid JSON, split by newlines and clean
            questions = [q.strip() for q in questions_text.split('\n') if q.strip() and not q.strip().startswith('```')]
            questions = [q.lstrip('0123456789.-) ') for q in questions if len(q) > 10]
        
        return GenerateQuestionsResponse(
            success=True,
            questions=questions[:7],  # Max 7 questions
            message="Questions generated successfully"
        )
        
    except Exception as e:
        logger.error(f"Failed to generate questions: {e}")
        return GenerateQuestionsResponse(
            success=False,
            questions=[],
            message=f"Error generating questions: {str(e)}"
        )

@api_router.post("/ai/generate-code", response_model=GenerateCodeResponse)
async def generate_code(request: GenerateCodeRequest):
    """
    Generate code files based on project description and answers using OpenRouter AI
    """
    try:
        # Get API key from database
        settings = await db.openrouter_settings.find_one({"user_id": "default"})
        if not settings or not settings.get("api_key"):
            return GenerateCodeResponse(
                success=False,
                files=[],
                message="Please configure your OpenRouter API key in Settings first."
            )
        
        api_key = decrypt_data(settings["api_key"])
        
        # Initialize OpenRouter client
        from openai import AsyncOpenAI
        client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1"
        )
        
        # Use a more powerful free model for code generation
        model = "meta-llama/llama-3.1-8b-instruct:free"
        
        # Build context from answers
        context = f"Project: {request.project_description}\n\nRequirements:\n"
        for key, value in request.answers.items():
            context += f"- {key}: {value}\n"
        
        system_prompt = """You are an expert full-stack developer. Generate complete, production-ready code 
based on the project requirements. Return your response as a JSON array of file objects.

Each file object must have:
- "filename": the file path/name
- "content": the complete file content
- "language": the programming language

Generate all necessary files including:
- Main application files
- Configuration files
- README.md with setup instructions
- Package/dependency files

Return ONLY valid JSON, nothing else."""
        
        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": context}
            ],
            temperature=0.7,
            max_tokens=4000
        )
        
        # Parse response
        import json
        code_text = response.choices[0].message.content.strip()
        
        # Extract JSON from markdown if needed
        if code_text.startswith('```'):
            code_text = code_text.split('```json')[1].split('```')[0] if '```json' in code_text else code_text.split('```')[1].split('```')[0]
        
        files = json.loads(code_text)
        
        return GenerateCodeResponse(
            success=True,
            files=files,
            message="Code generated successfully"
        )
        
    except Exception as e:
        logger.error(f"Failed to generate code: {e}")
        return GenerateCodeResponse(
            success=False,
            files=[],
            message=f"Error generating code: {str(e)}"
        )

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Shutdown is now handled by the lifespan context manager

# Make the server directly executable
if __name__ == "__main__":
    import uvicorn
    
    # Get host and port from environment or use defaults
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
