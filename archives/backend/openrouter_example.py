"""
Example usage of OpenRouter API with the stored API key.

This file demonstrates how to use the Multi-Model Router
from your AI agent documentation with the stored API key.
"""
import os
import asyncio
from openai import AsyncOpenAI
from motor.motor_asyncio import AsyncIOMotorClient
from utills import get_openrouter_api_key
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')


class MultiModelRouter:
    """
    Multi-Model Router for OpenRouter AI models
    Based on the architecture from ai-agent-prompts.md
    """
    
    # Free models available on OpenRouter
    MODELS = {
        "COMPLEX": "meta-llama/llama-4-maverick:free",  # 400B params, 256K context
        "MEDIUM": "meta-llama/llama-4-scout:free",      # 109B params, 512K context
        "SIMPLE": "anthropic/claude-3.5-sonnet",        # 200K context
        "FALLBACK": "google/gemini-pro-1.5"             # 1M context
    }
    
    def __init__(self, api_key: str):
        """Initialize the router with OpenRouter API key"""
        self.api_key = api_key
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1"
        )
    
    def calculate_complexity_score(self, prompt: str, task_type: str = "general") -> int:
        """
        Calculate complexity score (1-10) based on prompt analysis
        
        Args:
            prompt: User's request
            task_type: Type of task (full_stack, frontend, backend, simple)
        
        Returns:
            Complexity score from 1-10
        """
        score = 5  # Base score
        
        # Check for complex keywords
        complex_keywords = [
            "authentication", "database", "microservice", "architecture",
            "deployment", "security", "optimization", "scalability"
        ]
        score += sum(1 for keyword in complex_keywords if keyword in prompt.lower())
        
        # Adjust by task type
        task_weights = {
            "full_stack": 3,
            "backend": 2,
            "frontend": 1,
            "simple": 0
        }
        score += task_weights.get(task_type, 0)
        
        # Clamp to 1-10
        return max(1, min(10, score))
    
    def select_model(self, complexity_score: int) -> str:
        """
        Select appropriate model based on complexity score
        
        Args:
            complexity_score: Score from 1-10
        
        Returns:
            Model identifier string
        """
        if complexity_score >= 8:
            return self.MODELS["COMPLEX"]  # Llama 4 Maverick
        elif complexity_score >= 5:
            return self.MODELS["MEDIUM"]   # Llama 4 Scout
        elif complexity_score >= 3:
            return self.MODELS["SIMPLE"]   # Claude 3.5 Sonnet
        else:
            return self.MODELS["FALLBACK"] # Gemini Pro 1.5
    
    async def generate(
        self,
        prompt: str,
        task_type: str = "general",
        system_prompt: str = None,
        max_tokens: int = 2000,
        temperature: float = 0.7
    ) -> str:
        """
        Generate a response using the appropriate model
        
        Args:
            prompt: User's request
            task_type: Type of task for complexity scoring
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
        
        Returns:
            Generated response text
        """
        # Calculate complexity and select model
        complexity = self.calculate_complexity_score(prompt, task_type)
        model = self.select_model(complexity)
        
        print(f"📊 Complexity Score: {complexity}/10")
        print(f"🤖 Selected Model: {model}")
        
        # Build messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            # Make API call
            response = await self.client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            print(f"❌ Error with {model}: {str(e)}")
            
            # Fallback to simpler model
            if model != self.MODELS["FALLBACK"]:
                print(f"🔄 Falling back to {self.MODELS['FALLBACK']}")
                response = await self.client.chat.completions.create(
                    model=self.MODELS["FALLBACK"],
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=temperature
                )
                return response.choices[0].message.content
            else:
                raise


async def example_usage():
    """Example of how to use the Multi-Model Router with stored API key"""
    
    # Connect to MongoDB
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    
    # Retrieve the stored API key
    api_key = await get_openrouter_api_key(db)
    
    if not api_key:
        print("❌ No API key configured!")
        print("👉 Please add your OpenRouter API key in the Settings page")
        return
    
    print("✅ API key retrieved from database")
    print(f"🔑 Key: {api_key[:10]}...{api_key[-5:]}")
    
    # Initialize the router
    router = MultiModelRouter(api_key)
    
    # Example 1: Simple code generation
    print("=" * 60)
    print("Example 1: Simple React Component")
    print("=" * 60)
    
    response = await router.generate(
        prompt="Create a simple React button component with a counter",
        task_type="frontend",
        system_prompt="You are a helpful coding assistant specializing in React."
    )
    print(f"\n📝 Response:\n{response}\n")
    
    # Example 2: Complex architecture
    print("=" * 60)
    print("Example 2: Complex Full-Stack Architecture")
    print("=" * 60)
    
    response = await router.generate(
        prompt="Design a microservices architecture for an e-commerce platform with authentication, payment processing, and real-time inventory management",
        task_type="full_stack",
        system_prompt="You are an expert software architect."
    )
    print(f"\n📝 Response:\n{response}\n")
    
    # Close MongoDB connection
    client.close()


if __name__ == "__main__":
    # Run the example
    asyncio.run(example_usage())