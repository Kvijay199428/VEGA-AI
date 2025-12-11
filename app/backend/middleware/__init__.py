"""
Middleware Package
Contains middleware components for the FastAPI application
"""

from .cors import setup_cors, get_cors_config

__all__ = ['setup_cors', 'get_cors_config']
