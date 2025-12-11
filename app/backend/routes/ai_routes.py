# AI Generation Routes
# Handles all AI-powered code generation endpoints

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import logging
import json
import uuid
from datetime import datetime, timezone
import requests

from database import get_connection
from utils.encryption import decrypt_data
from utils.models import get_fallback_models, record_model_usage
from utils.system_prompts import (
    get_question_generation_prompt,
    get_answer_generation_prompt,
    get_code_generation_prompt,
    get_generation_config
)
from utils.session_manager import (
    create_session,
    retrieve_session,
    update_session,
    calculate_context_completeness
)
from utils.answer_strategy import strategy, AnswerMode

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI Generation"])

# Request/Response Models
class GenerateQuestionsRequest(BaseModel):
    project_description: str
    model: Optional[str] = None

class GenerateQuestionsResponse(BaseModel):
    questions: List[str]
    success: bool
    message: str = ""
    session_id: Optional[str] = None

class GenerateAnswersRequest(BaseModel):
    session_id: Optional[str] = None
    project_description: Optional[str] = None
    questions: List[str]

class GenerateAnswersResponse(BaseModel):
    answers: str
    success: bool
    message: str = ""

class SubmitAnswersRequest(BaseModel):
    session_id: str
    user_answers: dict  # {"question_id_or_index": "answer"}

class SubmitAnswersResponse(BaseModel):
    success: bool
    message: str
    context_score: Optional[float] = None

class GenerateCodeRequest(BaseModel):
    project_description: str
    answers: dict

class GenerateCodeResponse(BaseModel):
    files: List[dict]
    success: bool
    message: str = ""

# Endpoints
@router.post("/analyze-project", response_model=GenerateQuestionsResponse)
@router.post("/generate-questions", response_model=GenerateQuestionsResponse)
async def generate_questions(request: GenerateQuestionsRequest):
    """Generate clarifying questions for a project - analyze-project is an alias"""
    try:
        # Input validation
        if not request.project_description or len(request.project_description.strip()) < 10:
            return GenerateQuestionsResponse(
                success=False,
                questions=[],
                message="Project description must be at least 10 characters"
            )
        
        if len(request.project_description) > 5000:
            return GenerateQuestionsResponse(
                success=False,
                questions=[],
                message="Project description too long (max 5000 characters)"
            )
        
        # Get API key with error handling
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT api_key FROM openrouter_settings WHERE user_id = ? AND is_active = 1", ("default",))
            row = cursor.fetchone()
        except Exception as e:
            logger.error(f"Database error: {e}")
            return GenerateQuestionsResponse(
                success=False,
                questions=[],
                message="Database error. Please try again."
            )
        
        if not row:
            conn.close()
            return GenerateQuestionsResponse(
                success=False,
                questions=[],
                message="Please configure your OpenRouter API key in Settings first."
            )
        
        api_key = decrypt_data(row[0])
        
        # Get enabled models
        cursor.execute("SELECT enabled_models FROM model_preferences WHERE user_id = ?", ("default",))
        enabled_row = cursor.fetchone()
        conn.close()
        
        enabled_models = None
        if enabled_row and enabled_row[0]:
            try:
                enabled_models = json.loads(enabled_row[0])
            except:
                pass
        
        # Get fallback chain
        models_to_try = get_fallback_models(enabled_models, request.model)
        
        if not models_to_try:
            return GenerateQuestionsResponse(
                success=False,
                questions=[],
                message="No models available. Please enable models in Settings."
            )
        
        # Try each model
        last_error = None
        for model in models_to_try:
            try:
                logger.info(f"Attempting with model: {model}")
                
                # Get VEGA system prompt for question generation
                system_prompt = get_question_generation_prompt()
                
                # Get optimized config for code generation
                gen_config = get_generation_config()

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
                        ],
                        "temperature": gen_config['temperature'],
                        "max_tokens": 1024
                    },
                    timeout=60
                )
                
                response.raise_for_status()
                result = response.json()
                questions_text = result['choices'][0]['message']['content'].strip()
                
                # Parse questions
                try:
                    questions = json.loads(questions_text)
                    if isinstance(questions, list) and len(questions) > 0 and isinstance(questions[0], str):
                        if questions[0].startswith('['):
                            questions = json.loads(questions[0])
                except:
                    questions = [q.strip() for q in questions_text.split('\n') if q.strip() and len(q) > 10]
                    questions = [q.lstrip('0123456789.-) "[]') for q in questions]
                
                # Clean questions
                cleaned_questions = []
                for q in questions:
                    if isinstance(q, str):
                        q = q.strip().strip('"').strip()
                        q = q.lstrip('0123456789.-) ')
                        if len(q) > 10:
                            cleaned_questions.append(q)
                
                await record_model_usage(model)
                
                # Create session with full context
                session = create_session(request.project_description)
                update_session(session.session_id, questions=cleaned_questions[:7])
                
                logger.info(f"Session created: {session.session_id}")
                
                return GenerateQuestionsResponse(
                    success=True,
                    questions=cleaned_questions[:7],
                    message=f"Questions generated successfully using {model.split('/')[-1]}",
                    session_id=session.session_id
                )
                
            except Exception as e:
                logger.warning(f"Model {model} failed: {str(e)}")
                last_error = str(e)
                continue
        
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

@router.post("/auto-answer", response_model=GenerateAnswersResponse)
@router.post("/generate-answers", response_model=GenerateAnswersResponse)
async def generate_answers(request: GenerateAnswersRequest):
    """Auto-generate answers to questions - auto-answer is an alias"""
    try:
        # Get API key
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT api_key FROM openrouter_settings WHERE user_id = ? AND is_active = 1", ("default",))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return GenerateAnswersResponse(
                success=False,
                answers="",
                message="Please configure your OpenRouter API key in Settings."
            )
        
        api_key = decrypt_data(row[0])
        
        # Get enabled models
        cursor.execute("SELECT enabled_models FROM model_preferences WHERE user_id = ?", ("default",))
        enabled_row = cursor.fetchone()
        conn.close()
        
        enabled_models = None
        if enabled_row and enabled_row[0]:
            try:
                enabled_models = json.loads(enabled_row[0])
            except:
                pass
        
        models_to_try = get_fallback_models(enabled_models, None)
        
        if not models_to_try:
            return GenerateAnswersResponse(
                success=False,
                answers="",
                message="No models available. Please enable models in Settings."
            )
        
        # Retrieve session to get full context
        session = retrieve_session(request.session_id) if request.session_id else None
        
        # Calculate context completeness
        if session:
            context_score = calculate_context_completeness(session)
            project_desc = session.original_project_description
        else:
            context_score = 0.5 if request.project_description else 0.0
            project_desc = request.project_description or 'No description provided'
        
        logger.info(f"Context score: {context_score}")
        
        # Determine answer mode
        has_user_answers = bool(session and session.user_answers) if session else False
        mode = strategy.determine_mode(context_score, has_user_answers)
        
        logger.info(f"Answer mode: {mode}")
        
        # Handle REQUEST_INTERACTION mode
        if mode == AnswerMode.REQUEST_INTERACTION:
            return GenerateAnswersResponse(
                success=False,
                answers="",
                message="Insufficient context. Please provide more details or answer the questions manually."
            )
        
        # For both TEMPLATE_ANSWER and AUTO_ANSWER modes, call the AI with enhanced prompts
        # The difference is just in the message, not the functionality
        
        # Format questions
        questions_text = "\n".join([f"{i+1}. {q}" for i, q in enumerate(request.questions)])
        
        # Use enhanced prompt that allows reasonable assumptions
        enhanced_prompt = strategy.enhance_prompt_with_assumptions(project_desc, request.questions)
        
        # Get VEGA system prompt
        system_prompt = get_answer_generation_prompt(project_desc)
        
        # Get optimized config
        gen_config = get_generation_config()
        
        user_prompt = enhanced_prompt

        # Try models
        for model in models_to_try:
            try:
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
                            {"role": "user", "content": user_prompt}
                        ],
                        "temperature": gen_config['temperature'],
                        "max_tokens": 1024
                    },
                    timeout=60
                )
                
                response.raise_for_status()
                result = response.json()
                answers_text = result['choices'][0]['message']['content'].strip()
                
                await record_model_usage(model)
                
                # Update session with generated answers
                if session:
                    # Store answers as a combined string in user_answers
                    update_session(
                        request.session_id,
                        user_answers={"auto_generated": answers_text},
                        context_level="auto_answered"
                    )
                    logger.info(f"Session {request.session_id} updated with auto-generated answers")
                
                # Different message based on context mode
                success_message = f"Answers generated successfully using {model.split('/')[-1]}"
                if mode == AnswerMode.TEMPLATE_ANSWER:
                    success_message = f"Answers generated with reasonable assumptions using {model.split('/')[-1]}. Review and refine if needed."
                
                return GenerateAnswersResponse(
                    success=True,
                    answers=answers_text,
                    message=success_message
                )
                
            except Exception as e:
                logger.warning(f"Model {model} failed: {str(e)}")
                continue
        
        return GenerateAnswersResponse(
            success=False,
            answers="",
            message=f"All models failed to generate answers."
        )
        
    except Exception as e:
        logger.error(f"Failed to generate answers: {e}")
        return GenerateAnswersResponse(
            success=False,
            answers="",
            message=f"Error: {str(e)}"
        )

@router.post("/submit-answers", response_model=SubmitAnswersResponse)
async def submit_answers(request: SubmitAnswersRequest):
    """
    Accept user-provided answers to clarifying questions
    Updates session context for better code generation
    """
    try:
        # Retrieve session
        session = retrieve_session(request.session_id)
        
        if not session:
            return SubmitAnswersResponse(
                success=False,
                message="Session not found. Please regenerate questions."
            )
        
        # Update session with user answers
        update_session(
            request.session_id,
            user_answers=request.user_answers,
            context_level="enriched"
        )
        
        # Recalculate context score
        context_score = calculate_context_completeness(session)
        
        logger.info(f"User answers submitted. New context score: {context_score}")
        
        return SubmitAnswersResponse(
            success=True,
            message=f"Answers saved successfully. Context completeness: {int(context_score * 100)}%",
            context_score=context_score
        )
        
    except Exception as e:
        logger.error(f"Failed to submit answers: {e}")
        return SubmitAnswersResponse(
            success=False,
            message=f"Error: {str(e)}"
        )

@router.post("/generate-code", response_model=GenerateCodeResponse)
async def generate_code(request: GenerateCodeRequest):
    """Generate code files based on project description and answers"""
    try:
        # Get API key
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT api_key FROM openrouter_settings WHERE user_id = ? AND is_active = 1", ("default",))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return GenerateCodeResponse(
                success=False,
                files=[],
                message="Please configure your OpenRouter API key in Settings."
            )
        
        api_key = decrypt_data(row[0])
        
        # Get enabled models
        cursor.execute("SELECT enabled_models FROM model_preferences WHERE user_id = ?", ("default",))
        enabled_row = cursor.fetchone()
        conn.close()
        
        enabled_models = None
        if enabled_row and enabled_row[0]:
            try:
                enabled_models = json.loads(enabled_row[0])
            except:
                pass
        
        models_to_try = get_fallback_models(enabled_models, None)
        
        if not models_to_try:
            return GenerateCodeResponse(
                success=False,
                files=[],
                message="No models available. Please enable models in Settings."
            )
        
        # Build prompt - detect primary language from requirements
        language = 'Python'  # Default
        if 'javascript' in request.project_description.lower() or 'react' in request.project_description.lower():
            language = 'JavaScript'
        elif 'typescript' in request.project_description.lower():
            language = 'TypeScript'
        
        # Get VEGA system prompt for code generation
        system_prompt = get_code_generation_prompt(language)
        
        # Get optimized config for code generation
        gen_config = get_generation_config({'max_tokens': 4000})  # More tokens for code

        user_prompt = f"""Project: {request.project_description}

Requirements: {json.dumps(request.answers, indent=2)}

Generate all necessary code files for this project."""

        # Try models
        for model in models_to_try:
            try:
                logger.info(f"Generating code with model: {model}")
                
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
                            {"role": "user", "content": user_prompt}
                        ],
                        "temperature": gen_config['temperature'],
                        "max_tokens": gen_config['max_tokens'],
                        "top_p": gen_config['top_p']
                    },
                    timeout=120
                )
                
                response.raise_for_status()
                result = response.json()
                content = result['choices'][0]['message']['content'].strip()
                
                # Parse files
                try:
                    files = json.loads(content)
                except:
                    # Fallback parsing
                    files = [{
                        "path": "generated_code.txt",
                        "content": content,
                        "language": "text"
                    }]
                
                await record_model_usage(model)
                
                return GenerateCodeResponse(
                    success=True,
                    files=files,
                    message=f"Code generated successfully using {model.split('/')[-1]}"
                )
                
            except Exception as e:
                logger.warning(f"Model {model} failed: {str(e)}")
                continue
        
        return GenerateCodeResponse(
            success=False,
            files=[],
            message="All models failed to generate code."
        )
        
    except Exception as e:
        logger.error(f"Error generating code: {e}")
        return GenerateCodeResponse(
            success=False,
            files=[],
            message=f"Error: {str(e)}"
        )
