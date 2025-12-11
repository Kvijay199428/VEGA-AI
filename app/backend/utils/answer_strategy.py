"""
Answer Strategy Module

Implements intelligent answer generation with three modes:
- AUTO_ANSWER: Full context available, generate complete answers
- TEMPLATE_ANSWER: Partial context, provide scaffolded responses
- REQUEST_INTERACTION: Low context, request user input
"""

import logging
from typing import Dict, List, Optional, Tuple
from enum import Enum

logger = logging.getLogger(__name__)


class AnswerMode(str, Enum):
    AUTO_ANSWER = "AUTO_ANSWER"
    TEMPLATE_ANSWER = "TEMPLATE_ANSWER"
    REQUEST_INTERACTION = "REQUEST_INTERACTION"


class AnswerStrategy:
    """Intelligent answer strategy based on context completeness"""
    
    # Adjusted thresholds based on production requirements
    HIGH_CONTEXT_THRESHOLD = 0.75   # 75% context → AUTO_ANSWER
    # Raised from 70% to ensure better quality answers
    # Requires either: detailed description OR user answers
    
    MED_CONTEXT_THRESHOLD = 0.30    # 30-75% → TEMPLATE_ANSWER
    # Lowered to 30% to be more permissive with moderate descriptions
    # Provides reasonable assumptions with clear caveats
    
    # Below 30% → REQUEST_INTERACTION
    # Forces user engagement for better outcomes
    
    def determine_mode(
        self, 
        context_score: float,
        has_user_answers: bool = False
    ) -> AnswerMode:
        """
        Determine appropriate answer mode based on context completeness
        
        Args:
            context_score: Completeness score 0.0-1.0
            has_user_answers: Whether user has provided any answers
        
        Returns:
            AnswerMode enum
        """
        # If user has provided answers, always use AUTO_ANSWER
        if has_user_answers:
            return AnswerMode.AUTO_ANSWER
        
        # Otherwise use threshold-based logic
        if context_score >= self.HIGH_CONTEXT_THRESHOLD:
            return AnswerMode.AUTO_ANSWER
        elif context_score >= self.MED_CONTEXT_THRESHOLD:
            return AnswerMode.TEMPLATE_ANSWER
        else:
            return AnswerMode.REQUEST_INTERACTION
    
    def create_template_answer(
        self, 
        questions: List[str], 
        project_description: str
    ) -> str:
        """
        Create a templated answer with placeholders for missing info
        
        Args:
            questions: List of questions to address
            project_description: Original project description
        
        Returns:
            Templated answer string
        """
        template = f"""Based on the project description: "{project_description}"

Here are reasonable assumptions for the questions asked:

"""
        
        for i, question in enumerate(questions, 1):
            template += f"{i}. {question}\n"
            template += f"   → [Assumed answer based on typical use case - please provide specifics if different]\n\n"
        
        template += "\nNote: These are template answers. For better results, please provide specific answers to the questions above."
        
        return template
    
    def should_request_interaction(
        self,
        questions: List[str],
        context_score: float
    ) -> Tuple[bool, str]:
        """
        Determine if user interaction is required
        
        Returns:
            Tuple of (should_request, message)
        """
        if context_score < self.MED_CONTEXT_THRESHOLD:
            message = (
                "Insufficient context to generate accurate answers. "
                "Please answer the generated questions to provide more details."
            )
            return True, message
        
        return False, ""
    
    def format_interaction_response(
        self,
        questions: List[str],
        reason: str = ""
    ) -> Dict:
        """
        Format a response requesting user interaction
        
        Args:
            questions: Questions to ask user
            reason: Why interaction is needed
        
        Returns:
            Formatted response dictionary
        """
        return {
            "success": False,
            "mode": AnswerMode.REQUEST_INTERACTION,
            "message": reason or "Please answer these questions for better results:",
            "questions": questions,
            "next_step": "Use /api/ai/submit-answers endpoint to provide answers"
        }
    
    def enhance_prompt_with_assumptions(
        self,
        project_description: str,
        questions: List[str]
    ) -> str:
        """
        Enhance prompts to allow AI to make reasonable assumptions
        
        Args:
            project_description: Original project description
            questions: List of questions
        
        Returns:
            Enhanced prompt for LLM
        """
        prompt = f"""Based on this project description:
"{project_description}"

Answer the following questions by making reasonable assumptions based on:
- Common best practices for this type of project
- Industry standards
- Typical user expectations
- Modern development conventions

Questions:
"""
        for i, question in enumerate(questions, 1):
            prompt += f"{i}. {question}\n"
        
        prompt += """
Provide a comprehensive paragraph that addresses all questions naturally.
Make informed assumptions where specific details aren't provided.
State your assumptions clearly when making them.
"""
        
        return prompt


# Global strategy instance
strategy = AnswerStrategy()
