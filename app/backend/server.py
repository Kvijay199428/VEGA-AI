# Main Server - Simplified and Modular
# Imports routes from separate modules for better organization

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
import logging
from pathlib import Path

# Import database initialization
from database import init_database

# Import route modules
from routes import ai_routes, settings_routes
# Note: local_server routes are still in this file for now

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize database
init_database()
logger.info("✓ Database initialized")

# Create FastAPI app
app = FastAPI(
    title="AI Code Generator API",
    description="Backend API for AI-powered code generation",
    version="2.0.0"
)

# Include routers with /api prefix
app.include_router(ai_routes.router, prefix="/api")
app.include_router(settings_routes.router, prefix="/api")

# TODO: Move local server routes to separate file
# For now, keeping them here to avoid breaking changes
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
import json
from services.local_server_router import LocalServerRouter

# Local server router
local_router = APIRouter(prefix="/api/local-servers", tags=["Local Servers"])
local_server_manager = LocalServerRouter()

class ServerRegistration(BaseModel):
    name: str
    url: str
    type: str

class ServerResponse(BaseModel):
    success: bool
    message: str = ""
    server: Optional[Dict] = None

class ServersListResponse(BaseModel):
    success: bool
    servers: List[Dict] = []

@local_router.post("", response_model=ServerResponse)
async def register_server(server: ServerRegistration):
    """Register a new local LLM server"""
    try:
        # register_server now returns the full server object, not just ID
        server_data = local_server_manager.register_server(
            name=server.name,
            url=server.url,
            server_type=server.type
        )
        
        return ServerResponse(
            success=True,
            message="Server registered successfully",
            server=server_data
        )
    except Exception as e:
        logger.error(f"Error registering server: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@local_router.get("", response_model=ServersListResponse)
async def list_servers():
    """Get all registered local servers"""
    try:
        servers = local_server_manager.get_all_servers()
        return ServersListResponse(
            success=True,
            servers=servers
        )
    except Exception as e:
        logger.error(f"Error listing servers: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@local_router.post("/test-connection")
async def test_connection_without_save(request: Dict):
    """Test server connection WITHOUT saving to storage (for wizard)"""
    try:
        url = request.get("url")
        server_type = request.get("type")
        
        if not url or not server_type:
            raise HTTPException(status_code=400, detail="Missing required fields: url, type")
        
        result = await local_server_manager.test_connection_without_save(url, server_type)
        
        return {
            "success": result["status"] == "healthy",
            "status": result["status"],
            "message": result.get("message", ""),
            "responseTime": result.get("responseTime", 0),
            "modelCount": result.get("modelCount", 0)
        }
    except Exception as e:
        logger.error(f"Error testing connection: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@local_router.post("/detect-from-config")
async def detect_models_from_config(request: Dict):
    """Detect models from server config WITHOUT requiring server_id (for wizard)"""
    try:
        url = request.get("url")
        server_type = request.get("type")
        
        if not url or not server_type:
            raise HTTPException(status_code=400, detail="Missing required fields: url, type")
        
        result = await local_server_manager.detect_models_from_config(url, server_type)
        
        return {
            "success": result["status"] == "success",
            "status": result["status"],
            "models": result.get("models", []),
            "count": result.get("count", 0),
            "message": result.get("message", "")
        }
    except Exception as e:
        logger.error(f"Error detecting models: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@local_router.delete("/{server_id}")
async def delete_server(server_id: str):
    """Delete a registered server"""
    try:
        local_server_manager.delete_server(server_id)
        return {"success": True, "message": "Server deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting server: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@local_router.post("/{server_id}/test")
async def test_server_connection(server_id: str):
    """Test connection to a specific server"""
    try:
        result = await local_server_manager.test_connection(server_id)
        return result
    except Exception as e:
        logger.error(f"Error testing server {server_id}: {e}")
        return {
            "status": "error",
            "message": str(e),
            "error": str(e)
        }

@local_router.post("/{server_id}/detect")
async def detect_models(server_id: str):
    """Detect available models on a server"""
    try:
        result = await local_server_manager.detect_models(server_id)
        
        # Get all registered models across all servers
        all_registered = local_server_manager.get_all_registered_models()
        
        return {
            "status": result["status"],
            "models": result.get("models", []),
            "count": result.get("count", 0),
            "registeredModels": all_registered  # Frontend expects 'registeredModels'
        }
    except Exception as e:
        logger.error(f"Error detecting models: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@local_router.post("/{server_id}/register-models")
async def register_models(server_id: str, request: Dict):
    """Register selected models for a server"""
    try:
        model_ids = request.get("model_ids", [])
        local_server_manager.register_models(server_id, model_ids)
        
        return {
            "success": True,
            "message": f"Registered {len(model_ids)} models successfully"
        }
    except Exception as e:
        logger.error(f"Error registering models: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@local_router.post("/{server_id}/toggle-model")
async def toggle_model(server_id: str, request: Dict):
    """Enable or disable a specific model"""
    try:
        model_id = request.get("model_id")
        enabled = request.get("enabled", True)
        
        local_server_manager.toggle_model(server_id, model_id, enabled)
        
        return {
            "success": True,
            "message": f"Model {'enabled' if enabled else 'disabled'} successfully"
        }
    except Exception as e:
        logger.error(f"Error toggling model: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@local_router.post("/generate")
async def generate_with_local(request: Dict):
    """Generate code using a local model"""
    try:
        server_id = request.get("server_id")
        model_id = request.get("model_id")
        prompt = request.get("prompt", "")
        
        result = local_server_manager.generate(server_id, model_id, prompt)
        
        return {
            "success": True,
            "result": result
        }
    except Exception as e:
        logger.error(f"Error generating with local model: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Include local server router
app.include_router(local_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "2.0.0"}

# API root endpoint
@app.get("/api/")
async def api_root():
    return {"message": "Hello World"}

# Run server
if __name__ == "__main__":
    import uvicorn
    
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "9991"))
    
    logger.info(f"🚀 Starting AI Code Generator Backend Server...")
    logger.info(f"📡 Server running on http://{host}:{port}")
    logger.info(f"📚 API Documentation: http://{host}:{port}/docs")
    logger.info(f"✨ Modular architecture with separate route files")
    
    uvicorn.run(
        "server:app",  # Load server.py
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
