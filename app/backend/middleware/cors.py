"""
CORS Middleware Configuration
Handles Cross-Origin Resource Sharing for the FastAPI application
"""

from fastapi.middleware.cors import CORSMiddleware
import os
from typing import List

def get_allowed_origins() -> List[str]:
    """
    Get list of allowed origins from environment or use defaults
    """
    # Check environment variable first
    env_origins = os.environ.get('CORS_ORIGINS', '')
    
    if env_origins:
        return [origin.strip() for origin in env_origins.split(',')]
    
    # Temporary: Allow all origins for debugging
    # TODO: Restore specific origins after fixing CORS
    return ["*"]
    
    # Original specific origins (to be restored):
    # return [
    #     "http://localhost:2808",  # Docker frontend
    #     "http://localhost:2894",  # Development frontend
    #     "http://localhost:9992",  # Production frontend
    #     "http://127.0.0.1:2808",
    #     "http://127.0.0.1:2894",
    #     "http://127.0.0.1:9992",
    # ]

def setup_cors(app):
    """
    Configure CORS middleware for the FastAPI application
    
    IMPORTANT: This must be called BEFORE adding any routes
    to ensure OPTIONS preflight requests are handled correctly.
    
    Args:
        app: FastAPI application instance
    """
    # Use regex pattern to match localhost on any port
    # This works better with allow_credentials=True
    origin_regex = r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$"
    
    # Explicit header list - FastAPI CORSMiddleware doesn't handle "*" properly
    allowed_headers = [
        "accept",
        "accept-encoding",
        "accept-language",
        "authorization",
        "content-type",
        "dnt",
        "origin",
        "user-agent",
        "x-csrftoken",
        "x-requested-with",
        "cache-control",
        "pragma",
    ]
    
    app.add_middleware(
        CORSMiddleware,
        allow_origin_regex=origin_regex,  # Use regex instead of explicit list
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=allowed_headers,
        expose_headers=["*"],
        max_age=600,
    )
    
    return app

def get_cors_config():
    """
    Get CORS configuration as a dictionary
    Useful for logging or debugging
    """
    return {
        "allowed_origins": get_allowed_origins(),
        "allow_credentials": True,
        "allow_methods": ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"],
        "allow_headers": ["*"],
        "expose_headers": ["*"],
        "max_age": 600,
    }
