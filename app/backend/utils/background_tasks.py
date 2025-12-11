"""
Background Tasks Module

Periodic cleanup and maintenance tasks for the AI agent.
"""

import asyncio
import logging
from datetime import datetime
from utils.session_manager import cleanup_expired_sessions

logger = logging.getLogger(__name__)


async def periodic_session_cleanup():
    """Run session cleanup every hour"""
    while True:
        try:
            await asyncio.sleep(3600)  # 1 hour
            cleaned = cleanup_expired_sessions()
            logger.info(f"[Cleanup] Removed {cleaned} expired sessions at {datetime.now()}")
        except Exception as e:
            logger.error(f"[Cleanup] Error during periodic cleanup: {e}")


def start_background_tasks():
    """Start all background tasks"""
    asyncio.create_task(periodic_session_cleanup())
    logger.info("[Background Tasks] Started periodic session cleanup (1 hour interval)")
