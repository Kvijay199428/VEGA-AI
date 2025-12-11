"""
Session Management Module - Production Ready

Handles session storage, context tracking, and retrieval for AI agent workflows.
Features:
- Persistent file-based storage (fallback for Redis)
- Session expiration (TTL: 24 hours)
- Enhanced context scoring with justification
- Input validation and sanitization
"""

import json
import uuid
import os
import re
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, List, Any
import logging

logger = logging.getLogger(__name__)

# Session storage (in-memory + persistent backup)
SESSIONS = {}

# Path for persistent session storage
SESSION_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'sessions')

# Session configuration
SESSION_TTL_HOURS = 24  # Time to live
MAX_DESCRIPTION_LENGTH = 5000
MAX_QUESTIONS = 20
MAX_ANSWER_LENGTH = 2000


class SessionData:
    """Session data structure with validation"""
    
    def __init__(self, session_id: str, project_description: str):
        self.session_id = session_id
        self.original_project_description = self._sanitize_text(project_description)
        self.questions = []
        self.user_answers = {}
        self.context_level = "initial"
        self.created_at = datetime.now(timezone.utc)
        self.expires_at = datetime.now(timezone.utc) + timedelta(hours=SESSION_TTL_HOURS)
        self.updated_at = datetime.now(timezone.utc)
    
    @staticmethod
    def _sanitize_text(text: str) -> str:
        """Sanitize text input to prevent injection"""
        if not text:
            return ""
        # Remove control characters except newlines and tabs
        text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]', '', text)
        # Limit length
        return text[:MAX_DESCRIPTION_LENGTH]
    
    def is_expired(self) -> bool:
        """Check if session has expired"""
        return datetime.now(timezone.utc) > self.expires_at
    
    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "original_project_description": self.original_project_description,
            "questions": self.questions,
            "user_answers": self.user_answers,
            "context_level": self.context_level,
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SessionData':
        session = cls(data["session_id"], data["original_project_description"])
        session.questions = data.get("questions", [])[:MAX_QUESTIONS]
        session.user_answers = data.get("user_answers", {})
        session.context_level = data.get("context_level", "initial")
        session.created_at = datetime.fromisoformat(data.get("created_at", session.created_at.isoformat()))
        session.expires_at = datetime.fromisoformat(data.get("expires_at", session.expires_at.isoformat()))
        session.updated_at = datetime.fromisoformat(data.get("updated_at", session.updated_at.isoformat()))
        return session


def _ensure_session_dir():
    """Ensure session directory exists"""
    os.makedirs(SESSION_DIR, exist_ok=True)


def _persist_session(session: SessionData):
    """Persist session to disk"""
    try:
        _ensure_session_dir()
        filepath = os.path.join(SESSION_DIR, f"{session.session_id}.json")
        with open(filepath, 'w') as f:
            json.dump(session.to_dict(), f, indent=2)
    except Exception as e:
        logger.error(f"Failed to persist session {session.session_id}: {e}")


def _load_session_from_disk(session_id: str) -> Optional[SessionData]:
    """Load session from disk"""
    try:
        filepath = os.path.join(SESSION_DIR, f"{session_id}.json")
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                data = json.load(f)
            return SessionData.from_dict(data)
    except Exception as e:
        logger.error(f"Failed to load session {session_id}: {e}")
    return None


def create_session(project_description: str) -> SessionData:
    """Create a new session with project description"""
    if not project_description or len(project_description.strip()) < 10:
        raise ValueError("Project description must be at least 10 characters")
    
    session_id = str(uuid.uuid4())
    session = SessionData(session_id, project_description)
    SESSIONS[session_id] = session
    _persist_session(session)
    logger.info(f"Session created: {session_id} (expires: {session.expires_at})")
    return session


def retrieve_session(session_id: str) -> Optional[SessionData]:
    """Retrieve session by ID (memory first, then disk)"""
    # Try memory first
    session = SESSIONS.get(session_id)
    
    # Try disk if not in memory
    if not session:
        session = _load_session_from_disk(session_id)
        if session:
            SESSIONS[session_id] = session
    
    # Check expiration
    if session and session.is_expired():
        delete_session(session_id)
        return None
    
    return session


def update_session(session_id: str, **updates) -> bool:
    """Update session with new data"""
    session = retrieve_session(session_id)
    if not session:
        return False
    
    # Validate updates
    if 'questions' in updates:
        updates['questions'] = updates['questions'][:MAX_QUESTIONS]
    
    if 'user_answers' in updates:
        # Sanitize answers
        sanitized = {}
        for k, v in updates['user_answers'].items():
            if isinstance(v, str):
                sanitized[k] = SessionData._sanitize_text(v)[:MAX_ANSWER_LENGTH]
        updates['user_answers'] = sanitized
    
    for key, value in updates.items():
        if hasattr(session, key):
            setattr(session, key, value)
    
    session.updated_at = datetime.now(timezone.utc)
    _persist_session(session)
    return True


def calculate_context_completeness(session: SessionData) -> float:
    """
    Calculate context completeness score (0.0 to 1.0)
    
    Enhanced scoring with justification:
    - Base description quality: 0.4 (40% weight)
      * Length-based scoring (longer = more detail)
      * Keyword density (technical terms)
    - Questions generated: 0.1 (10% weight)
      * Shows analysis completed
    - User answers: 0.5 (50% weight)
      * Proportional to answered questions
      * Higher weight = user input most valuable
    
    Thresholds:
    - < 0.4 (40%): REQUEST_INTERACTION - need user input
    - 0.4-0.75: TEMPLATE_ANSWER - partial context
    - > 0.75 (75%): AUTO_ANSWER - sufficient context
    """
    score = 0.0
    
    # 1. Description quality score (0.4 max)
    desc = session.original_project_description or ""
    desc_len = len(desc.strip())
    
    if desc_len > 50:  # Lowered from 100 to be more permissive
        # Length scoring: More generous - 100 chars = 0.25, 300+ chars = 0.35
        length_score = min(0.35, (desc_len / 300) * 0.35)
        
        # Keyword density: technical terms increase score (more permissive)
        keywords = ['api', 'database', 'auth', 'react', 'python', 'jsx', 'component', 
                   'function', 'class', 'async', 'REST', 'GraphQL', 'typescript', 
                   'logo', 'script', 'app', 'web', 'generate', 'create']
        keyword_count = sum(1 for kw in keywords if kw.lower() in desc.lower())
        keyword_score = min(0.15, keyword_count * 0.03)  # Increased multiplier
        
        score += length_score + keyword_score
    elif desc_len > 20:  # Very short descriptions still get some credit
        score += 0.2
    
    # 2. Questions generated (0.1 max)
    if session.questions and len(session.questions) >= 3:
        score += 0.1
    
    # 3. User answers (0.5 max, proportional)
    if session.questions and session.user_answers:
        answered_count = len(session.user_answers)
        total_questions = len(session.questions)
        answer_ratio = min(1.0, answered_count / total_questions)
        score += 0.5 * answer_ratio
    
    return min(score, 1.0)


def delete_session(session_id: str) -> bool:
    """Delete a session from memory and disk"""
    # Remove from memory
    if session_id in SESSIONS:
        del SESSIONS[session_id]
    
    # Remove from disk
    try:
        filepath = os.path.join(SESSION_DIR, f"{session_id}.json")
        if os.path.exists(filepath):
            os.remove(filepath)
    except Exception as e:
        logger.error(f"Failed to delete session file {session_id}: {e}")
    
    return True


def cleanup_expired_sessions():
    """Clean up expired sessions (run periodically)"""
    cleaned = 0
    
    # Clean memory
    expired_ids = [sid for sid, sess in SESSIONS.items() if sess.is_expired()]
    for sid in expired_ids:
        delete_session(sid)
        cleaned += 1
    
    # Clean disk
    try:
        if os.path.exists(SESSION_DIR):
            for filename in os.listdir(SESSION_DIR):
                if filename.endswith('.json'):
                    filepath = os.path.join(SESSION_DIR, filename)
                    try:
                        with open(filepath, 'r') as f:
                            data = json.load(f)
                        expires = datetime.fromisoformat(data.get('expires_at', ''))
                        if datetime.now(timezone.utc) > expires:
                            os.remove(filepath)
                            cleaned += 1
                    except Exception as e:
                        logger.error(f"Error processing {filename}: {e}")
    except Exception as e:
        logger.error(f"Error cleaning session directory: {e}")
    
    logger.info(f"Cleaned {cleaned} expired sessions")
    return cleaned

