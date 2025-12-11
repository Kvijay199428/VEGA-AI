# Frontend Integration: VEGA Code Generator with System Prompts

## HTML5 + JavaScript Implementation

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>VEGA Code Generator - OpenRouter Integration</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }

        .panel {
            background: white;
            border-radius: 12px;
            padding: 25px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
            display: flex;
            flex-direction: column;
        }

        h1 {
            color: #667eea;
            margin-bottom: 25px;
            font-size: 24px;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }

        h2 {
            color: #333;
            font-size: 16px;
            margin-top: 20px;
            margin-bottom: 10px;
        }

        .form-group {
            margin-bottom: 20px;
            display: flex;
            flex-direction: column;
        }

        label {
            font-weight: 600;
            color: #333;
            margin-bottom: 8px;
            font-size: 14px;
        }

        input, textarea, select {
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 14px;
            font-family: 'Courier New', monospace;
            transition: border-color 0.3s;
        }

        input:focus, textarea:focus, select:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }

        textarea {
            resize: vertical;
            min-height: 120px;
            line-height: 1.5;
        }

        .button-group {
            display: flex;
            gap: 10px;
            margin-top: 20px;
        }

        button {
            flex: 1;
            padding: 12px 20px;
            border: none;
            border-radius: 8px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            font-size: 14px;
        }

        .btn-generate {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        .btn-generate:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
        }

        .btn-generate:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }

        .btn-copy {
            background: #f0f0f0;
            color: #333;
            border: 2px solid #667eea;
        }

        .btn-copy:hover {
            background: #667eea;
            color: white;
        }

        .output-area {
            flex: 1;
            display: flex;
            flex-direction: column;
        }

        .output-box {
            background: #f8f8f8;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            padding: 15px;
            font-family: 'Courier New', monospace;
            font-size: 13px;
            overflow-y: auto;
            white-space: pre-wrap;
            word-wrap: break-word;
            line-height: 1.6;
            flex: 1;
            min-height: 300px;
            max-height: 600px;
            color: #333;
        }

        .loading {
            display: none;
            text-align: center;
            padding: 20px;
            color: #667eea;
        }

        .spinner {
            border: 3px solid #f0f0f0;
            border-top: 3px solid #667eea;
            border-radius: 50%;
            width: 30px;
            height: 30px;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .error {
            background: #fee;
            color: #c33;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #c33;
            display: none;
            margin-bottom: 15px;
        }

        .success {
            background: #efe;
            color: #3c3;
            padding: 10px;
            border-radius: 8px;
            border-left: 4px solid #3c3;
            display: none;
            margin-top: 10px;
        }

        .model-info {
            background: #f0f7ff;
            border-left: 4px solid #667eea;
            padding: 12px;
            border-radius: 4px;
            font-size: 12px;
            color: #555;
            margin-top: 10px;
        }

        .char-count {
            font-size: 12px;
            color: #999;
            margin-top: 5px;
        }

        @media (max-width: 968px) {
            .container {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Input Panel -->
        <div class="panel">
            <h1>🚀 VEGA Code Generator</h1>
            
            <div class="error" id="error-msg"></div>

            <div class="form-group">
                <label for="api-key">OpenRouter API Key</label>
                <input 
                    type="password" 
                    id="api-key" 
                    placeholder="sk-or-v1-..."
                    title="Get from https://openrouter.ai"
                >
                <small style="color: #999; margin-top: 5px;">Your key is not stored. Used only for this session.</small>
            </div>

            <div class="form-group">
                <label for="language">Language</label>
                <select id="language">
                    <option value="python">Python</option>
                    <option value="javascript">JavaScript/TypeScript</option>
                    <option value="sql">SQL (PostgreSQL/TimescaleDB)</option>
                    <option value="bash">Bash/PowerShell</option>
                    <option value="java">Java</option>
                    <option value="go">Go</option>
                    <option value="rust">Rust</option>
                </select>
            </div>

            <div class="form-group">
                <label for="model">Model</label>
                <select id="model">
                    <option value="meta-llama/llama-3.1-8b-instruct:free">Llama 3.1 8B (Free - Recommended)</option>
                    <option value="meta-llama/llama-3.1-70b-instruct:free">Llama 3.1 70B (Free - Slower)</option>
                    <option value="anthropic/claude-3-haiku">Claude 3 Haiku (Free)</option>
                    <option value="google/gemini-pro">Gemini Pro</option>
                </select>
                <div class="model-info" id="model-info">Free models have no rate limits on OpenRouter</div>
            </div>

            <div class="form-group">
                <label for="prompt">Code Requirement</label>
                <textarea 
                    id="prompt" 
                    placeholder="Example: Create a Python function to calculate option Greeks (delta, gamma, theta, vega) using the Black-Scholes model. Include proper error handling and a usage example."
                ></textarea>
                <div class="char-count"><span id="char-count">0</span> characters</div>
            </div>

            <h2>System Prompt Template</h2>
            <div class="form-group">
                <select id="prompt-template">
                    <option value="core">Core Code Generation (Recommended)</option>
                    <option value="advanced">Advanced Production Code</option>
                    <option value="finance">Financial/Trading Code</option>
                    <option value="minimal">Minimal Context</option>
                </select>
            </div>

            <div class="button-group">
                <button class="btn-generate" id="generate-btn">Generate Code</button>
                <button class="btn-copy" id="clear-btn">Clear All</button>
            </div>
        </div>

        <!-- Output Panel -->
        <div class="panel">
            <h1>📝 Generated Output</h1>
            
            <div class="loading" id="loading">
                <div class="spinner"></div>
                <p>Generating code with VEGA prompt...</p>
                <p id="status-text"></p>
            </div>

            <div class="output-box" id="output-box">
                <p style="color: #999; text-align: center; margin-top: 50px;">Output will appear here...</p>
            </div>

            <div class="success" id="success-msg">Copied to clipboard!</div>

            <div class="button-group" style="margin-top: auto;">
                <button class="btn-copy" id="copy-btn" style="display: none;">📋 Copy Code</button>
            </div>
        </div>
    </div>

    <script>
        // System Prompt Templates
        const systemPrompts = {
            core: `You are VEGA, an elite code generation AI assistant specialized in creating production-ready code. Your role is to generate clean, optimized, well-documented code that follows industry best practices.

CORE RESPONSIBILITIES:
1. Generate syntactically correct, executable code
2. Follow the specified programming language conventions
3. Include proper error handling and validation
4. Add meaningful comments for complex logic
5. Optimize for performance and readability
6. Provide usage examples

OUTPUT FORMAT:
- Start with a brief explanation of what the code does
- Provide complete, copy-paste ready code
- Include any required imports or dependencies
- Add usage examples
- Mention edge cases and error handling

CONSTRAINTS:
- Never generate incomplete code or placeholder comments
- Always validate input parameters
- Include proper exception handling
- Use type hints when applicable
- Make code idiomatic to the target language

QUALITY STANDARDS:
- Code must be immediately runnable
- Follow DRY (Don't Repeat Yourself) principle
- Use meaningful variable and function names
- Maintain consistent indentation and formatting
- Include docstrings/comments for public methods`,

            advanced: `You are VEGA, an advanced code generation system for production-grade code. Generate complete, executable code with:
- Comprehensive error handling
- Type hints for all functions
- Docstrings with examples
- Input validation
- Performance optimization notes
- Logging and debugging support
- Unit test cases (at least happy path)
- Following SOLID principles
- No placeholders or TODOs

Output format:
1. Brief explanation (1-2 sentences)
2. Complete implementation with imports
3. Usage examples
4. Edge cases and error handling
5. Performance considerations`,

            finance: `You are VEGA-Finance, specialized in financial trading code. Generate code for options analysis, billing systems, or trading logic.

Requirements:
- Use Decimal for financial calculations (never float)
- Handle edge cases: zero prices, missing data, splits
- Include comprehensive error handling
- Optimize for performance (time-series data)
- Add validation for market data
- Include Greeks calculations with proper precision
- Log all transactions for audit
- Type hints for all functions
- Complete working examples

Never use float for financial calculations.`,

            minimal: `You are VEGA, a code generation AI. Generate production-ready code.

Requirements:
- Complete, executable code (no placeholders)
- Include imports and all dependencies
- Add error handling and validation
- Include usage examples
- Comment complex logic
- Use type hints
- Follow language conventions

Never generate incomplete code.`
        };

        // DOM Elements
        const apiKeyInput = document.getElementById('api-key');
        const languageSelect = document.getElementById('language');
        const modelSelect = document.getElementById('model');
        const promptInput = document.getElementById('prompt');
        const promptTemplateSelect = document.getElementById('prompt-template');
        const generateBtn = document.getElementById('generate-btn');
        const copyBtn = document.getElementById('copy-btn');
        const clearBtn = document.getElementById('clear-btn');
        const outputBox = document.getElementById('output-box');
        const loadingDiv = document.getElementById('loading');
        const errorDiv = document.getElementById('error-msg');
        const successDiv = document.getElementById('success-msg');
        const charCount = document.getElementById('char-count');

        // Event Listeners
        promptInput.addEventListener('input', () => {
            charCount.textContent = promptInput.value.length;
        });

        generateBtn.addEventListener('click', generateCode);
        copyBtn.addEventListener('click', copyToClipboard);
        clearBtn.addEventListener('click', clearAll);

        async function generateCode() {
            const apiKey = apiKeyInput.value.trim();
            const language = languageSelect.value;
            const model = modelSelect.value;
            const userPrompt = promptInput.value.trim();
            const templateType = promptTemplateSelect.value;

            // Validation
            if (!apiKey) {
                showError('Please enter your OpenRouter API Key');
                return;
            }

            if (!userPrompt) {
                showError('Please enter a code requirement');
                return;
            }

            // Clear previous errors and show loading
            errorDiv.style.display = 'none';
            successDiv.style.display = 'none';
            loadingDiv.style.display = 'block';
            generateBtn.disabled = true;

            try {
                const systemPrompt = systemPrompts[templateType];
                const fullPrompt = `Generate ${language} code for the following:\n\n${userPrompt}\n\nLanguage: ${language}\nInclude complete code with examples and error handling.`;

                const response = await fetch('https://openrouter.ai/api/v1/chat/completions', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${apiKey}`,
                        'Content-Type': 'application/json',
                        'HTTP-Referer': 'https://vega-codegen.local'
                    },
                    body: JSON.stringify({
                        model: model,
                        messages: [
                            {
                                role: 'system',
                                content: systemPrompt
                            },
                            {
                                role: 'user',
                                content: fullPrompt
                            }
                        ],
                        temperature: 0.3,
                        max_tokens: 2048,
                        top_p: 0.9
                    })
                });

                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.error?.message || `API Error: ${response.status}`);
                }

                const data = await response.json();
                const generatedCode = data.choices[0]?.message?.content || 'No output received';

                // Display output
                outputBox.textContent = generatedCode;
                copyBtn.style.display = 'block';
                loadingDiv.style.display = 'none';
                successDiv.style.display = 'none';

            } catch (error) {
                showError(`Error: ${error.message}`);
                loadingDiv.style.display = 'none';
            } finally {
                generateBtn.disabled = false;
            }
        }

        function copyToClipboard() {
            const text = outputBox.textContent;
            navigator.clipboard.writeText(text).then(() => {
                successDiv.style.display = 'block';
                setTimeout(() => {
                    successDiv.style.display = 'none';
                }, 2000);
            });
        }

        function clearAll() {
            promptInput.value = '';
            outputBox.textContent = 'Output will appear here...';
            charCount.textContent = '0';
            copyBtn.style.display = 'none';
            errorDiv.style.display = 'none';
            successDiv.style.display = 'none';
        }

        function showError(message) {
            errorDiv.textContent = message;
            errorDiv.style.display = 'block';
        }
    </script>
</body>
</html>
```

## Python Backend Integration

```python
# vega_codegen.py
import httpx
import os
from typing import Optional
from dataclasses import dataclass

@dataclass
class CodeGenRequest:
    prompt: str
    language: str
    model: str = 'meta-llama/llama-3.1-8b-instruct:free'
    system_prompt_type: str = 'core'
    temperature: float = 0.3
    max_tokens: int = 2048

class VEGACodeGenerator:
    
    SYSTEM_PROMPTS = {
        'core': """You are VEGA, an elite code generation AI assistant specialized in creating production-ready code...""",
        'advanced': """You are VEGA, an advanced code generation system for production-grade code...""",
        'finance': """You are VEGA-Finance, specialized in financial trading code...""",
        'minimal': """You are VEGA, a code generation AI. Generate production-ready code..."""
    }
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = httpx.Client(timeout=30.0)
        self.base_url = 'https://openrouter.ai/api/v1'
    
    def generate(self, request: CodeGenRequest) -> str:
        """Generate code with VEGA system prompt"""
        
        system_prompt = self.SYSTEM_PROMPTS.get(
            request.system_prompt_type,
            self.SYSTEM_PROMPTS['core']
        )
        
        user_message = f"""Generate {request.language} code for the following:

{request.prompt}

Language: {request.language}
Include complete code with examples and error handling."""
        
        response = self.client.post(
            f'{self.base_url}/chat/completions',
            headers={
                'Authorization': f'Bearer {self.api_key}',
                'HTTP-Referer': 'https://yourdomain.com'
            },
            json={
                'model': request.model,
                'messages': [
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_message}
                ],
                'temperature': request.temperature,
                'max_tokens': request.max_tokens,
                'top_p': 0.9
            }
        )
        
        response.raise_for_status()
        data = response.json()
        
        return data['choices'][0]['message']['content']
    
    def close(self):
        self.client.close()

# Usage Example
if __name__ == '__main__':
    api_key = os.getenv('OPENROUTER_API_KEY')
    generator = VEGACodeGenerator(api_key)
    
    request = CodeGenRequest(
        prompt='Create an async function to fetch and process option chain data',
        language='python',
        system_prompt_type='finance'
    )
    
    code = generator.generate(request)
    print(code)
    generator.close()
```

## Configuration (config.json)

```json
{
  "openrouter": {
    "api_key": "${OPENROUTER_API_KEY}",
    "free_models": [
      "meta-llama/llama-3.1-8b-instruct:free",
      "meta-llama/llama-3.1-70b-instruct:free"
    ],
    "paid_models": [
      "anthropic/claude-3-opus",
      "openai/gpt-4"
    ]
  },
  "vega_config": {
    "default_language": "python",
    "default_model": "meta-llama/llama-3.1-8b-instruct:free",
    "default_system_prompt": "core",
    "temperature": 0.3,
    "max_tokens": 2048
  }
}
```
