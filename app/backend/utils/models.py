# Utility functions for model management
# Handles model selection, fallback chains, and usage tracking

import logging
import json
from datetime import datetime, timezone
from database import get_connection

logger = logging.getLogger(__name__)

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
    try:
        from config.models import get_recommended_models
        recommended = get_recommended_models()
        if recommended:
            return [m['id'] for m in recommended]
    except:
        pass
    
    # Final fallback - use a few reliable models
    return [
        "anthropic/claude-3-haiku",
        "google/gemini-flash-1.5",
        "meta-llama/llama-3.1-8b-instruct:free"
    ]

def get_model_stats():
    """Get model usage statistics"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT total_requests, model_usage FROM model_stats WHERE user_id = ?", ("default",))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "total_requests": row[0],
                "model_usage": json.loads(row[1]) if row[1] else {},
                "last_used": None
            }
        return {"total_requests": 0, "model_usage": {}, "last_used": None}
    except Exception as e:
        logger.error(f"Failed to get model stats: {e}")
        return {"total_requests": 0, "model_usage": {}, "last_used": None}
