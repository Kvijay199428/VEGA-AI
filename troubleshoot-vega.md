# Quick Fix Guide: VEGA Generic Response Issue

## Summary
**Problem**: Free OpenRouter models returning generic, context-agnostic responses  
**Root Cause**: No system prompt + vague user prompts  
**Solution**: Implement structured system prompts + refined user prompts

---

## IMMEDIATE FIX (5 Minutes)

### Step 1: Verify System Prompt is Being Sent

**Check your API call structure in Network tab:**

✅ **CORRECT**:
```json
{
  "model": "meta-llama/llama-3.1-8b-instruct:free",
  "messages": [
    {
      "role": "system",
      "content": "You are VEGA, an elite code generation AI..."
    },
    {
      "role": "user",
      "content": "Generate Python code for calculating option Greeks..."
    }
  ],
  "temperature": 0.3,
  "max_tokens": 2048
}
```

❌ **WRONG** (What you probably have):
```json
{
  "model": "claude-3-haiku",
  "messages": [
    {
      "role": "user",
      "content": "Generate some code for me please"
    }
  ]
}
```

### Step 2: Copy-Paste the Prompt Template

Replace your current system prompt with **this exact text**:

```
You are VEGA, an elite code generation AI assistant. Your sole purpose is to generate production-ready, complete, executable code.

RULES:
1. NEVER generate incomplete code, placeholders, or TODOs
2. ALWAYS include all necessary imports and dependencies
3. ALWAYS include error handling and input validation
4. ALWAYS use type hints (Python/TypeScript)
5. ALWAYS provide usage examples
6. ALWAYS comment complex logic
7. Code must be copy-paste ready and immediately runnable

OUTPUT STRUCTURE:
- Brief explanation (1-2 sentences)
- Complete code block with imports
- Usage example
- Edge cases/error handling notes

LANGUAGE: {LANGUAGE}
REQUIREMENT: {USER_REQUIREMENT}
```

### Step 3: Make Your User Prompt Specific

❌ **BAD**: "Generate a code generator"  
✅ **GOOD**: "Create a Python async function to fetch option chain data from Nifty 50, calculate Greeks (delta, gamma, theta, vega) using Black-Scholes model, include Decimal precision, error handling for missing data, and usage examples."

### Step 4: Adjust Temperature

```javascript
// For code generation - use LOW temperature (deterministic)
"temperature": 0.3,  // ← This is important!

// NOT this:
"temperature": 0.7   // ← This causes randomness and generic responses
```

---

## TESTING: Before/After Comparison

### Test Case: Option Greeks Calculator

#### BEFORE (Wrong approach):
```
Temperature: 0.7
No system prompt
Prompt: "create option greeks code"

Result: Generic explanation without code
```

#### AFTER (Correct approach):
```
Temperature: 0.3
System prompt: VEGA prompt (from templates)
Prompt: "Create Python function to calculate Black-Scholes Greeks (delta, gamma, theta, vega) with Decimal precision, error handling for edge cases, and unit tests"

Result: Complete, working code with all required features
```

---

## Network Tab Checklist

Open **DevTools → Network Tab → Filter: XHR** and verify:

- [ ] Request URL: `https://openrouter.ai/api/v1/chat/completions`
- [ ] Method: `POST`
- [ ] Headers include: `Authorization: Bearer sk-or-v1-...`
- [ ] Request body has `"system"` role message BEFORE `"user"` role
- [ ] Response status: `200` (not 401, 429, 500)
- [ ] Response has: `"success": true` (or check `choices[0].message.content` exists)
- [ ] `temperature` is between 0.2-0.5
- [ ] `max_tokens` is at least 1024

If system message is missing → your code isn't sending it correctly.

---

## Model Selection Guide

| Model | Best For | Cost | Speed | Code Quality |
|-------|----------|------|-------|--------------|
| `llama-3.1-8b:free` | Quick code gen | Free | Fast | Very Good |
| `llama-3.1-70b:free` | Complex code | Free | Slower | Excellent |
| `claude-3-haiku` | Chat/general | Free | Medium | Good |
| `claude-3-opus` | Production | $ | Medium | Best |
| `gpt-4` | Advanced | $$ | Slow | Best |

**Recommendation for code**: Use `meta-llama/llama-3.1-8b-instruct:free` with proper system prompt

---

## Debugging Responses

### If you get: "Generally, an AI-powered code generation tool would need..."

**This means**: No system prompt or generic prompt  
**Fix**: Add the VEGA system prompt + specific requirement

### If you get: Incomplete code with "[implement here]"

**This means**: Model isn't bound by constraints  
**Fix**: Add to system prompt: "NEVER generate incomplete code or placeholders"

### If you get: Code in wrong language

**This means**: User prompt doesn't specify language clearly  
**Fix**: Add to prompt: "Generate {LANGUAGE} code:" + include language in system prompt

### If you get: Code that's too generic (no domain specifics)

**This means**: Not enough context in user prompt  
**Fix**: Include library names, versions, specific algorithm names, constraints

---

## Common Mistakes (Easy to Fix)

### ❌ MISTAKE 1: Wrong Temperature

```javascript
// WRONG - causes generic, rambling responses
"temperature": 1.0  // Too creative for code

// RIGHT - deterministic code generation
"temperature": 0.3  // Perfect for code
```

**Fix**: Change one number. That's it.

---

### ❌ MISTAKE 2: System Prompt Not in Messages Array

```javascript
// WRONG
{
  "system_prompt": "You are VEGA...",  // ← Wrong location!
  "messages": [...]
}

// RIGHT
{
  "messages": [
    {"role": "system", "content": "You are VEGA..."},
    {"role": "user", "content": "..."}
  ]
}
```

**Fix**: Move system prompt into messages array with `role: "system"`

---

### ❌ MISTAKE 3: Using Wrong Model

```javascript
// WRONG for code
"model": "claude-3-haiku"  // Chat model, not optimized for code

// RIGHT for code
"model": "meta-llama/llama-3.1-8b-instruct:free"  // Code-tuned
```

**Fix**: Switch to Llama model for better code generation

---

### ❌ MISTAKE 4: Vague Requirements

```
// WRONG
"Generate code for trading"

// RIGHT
"Create a Python async function that:
- Uses asyncio for concurrent requests
- Fetches Nifty 50 option chain from NSE API
- Calculates Greeks using Black-Scholes formula
- Uses Decimal for price precision
- Handles network errors gracefully
- Includes type hints
- Has docstrings and unit tests"
```

**Fix**: Be 10x more specific in your prompt

---

## One-Minute Fix Checklist

```
[ ] System prompt added to messages array with role: "system"
[ ] System prompt is the FIRST message (before user)
[ ] Temperature set to 0.3
[ ] max_tokens set to at least 1024
[ ] Model is meta-llama/llama-3.1-8b-instruct:free (not haiku)
[ ] User prompt is specific (not "write code", but exact requirements)
[ ] User prompt includes language, libraries, constraints
[ ] Tested in Postman/Python before frontend
[ ] Network tab shows correct JSON structure
[ ] API key is valid (starts with sk-or-v1-)
```

If all ✓, refresh your page and try again.

---

## Testing with cURL (Copy-Paste Ready)

```bash
curl -X POST https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer sk-or-v1-YOUR-KEY-HERE" \
  -H "Content-Type: application/json" \
  -H "HTTP-Referer: https://yourdomain.com" \
  -d '{
    "model": "meta-llama/llama-3.1-8b-instruct:free",
    "temperature": 0.3,
    "max_tokens": 2048,
    "messages": [
      {
        "role": "system",
        "content": "You are VEGA, an elite code generation AI. Generate complete, production-ready code with error handling, type hints, and examples. NEVER generate incomplete code or placeholders."
      },
      {
        "role": "user",
        "content": "Create a Python function to calculate Black-Scholes option Greeks (delta, gamma, theta, vega). Use Decimal for precision. Include error handling and usage examples."
      }
    ]
  }'
```

**Expected response**: Complete Python code, not generic explanation.

---

## Testing with Python (Copy-Paste Ready)

```python
import httpx
import json

api_key = "sk-or-v1-YOUR-KEY"
response = httpx.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": "https://yourdomain.com"
    },
    json={
        "model": "meta-llama/llama-3.1-8b-instruct:free",
        "temperature": 0.3,
        "max_tokens": 2048,
        "messages": [
            {
                "role": "system",
                "content": "You are VEGA, an elite code generation AI. Generate complete, production-ready Python code with error handling, type hints, docstrings, and usage examples. NEVER incomplete code or placeholders."
            },
            {
                "role": "user",
                "content": "Create an async Python function using asyncio to fetch option chain data from NSE API, calculate Greeks using Black-Scholes, handle errors, include type hints and docstrings."
            }
        ]
    }
)

print(response.json()['choices'][0]['message']['content'])
```

---

## Still Not Working?

### Step 1: Verify Response Format
```python
response = httpx.post(...)
data = response.json()

# Check if this exists
if 'error' in data:
    print(f"API Error: {data['error']}")
else:
    code = data['choices'][0]['message']['content']
    print(code)
```

### Step 2: Check API Limits
- Free models on OpenRouter have no rate limits
- But check: OpenRouter dashboard → Usage

### Step 3: Test Basic Prompt First
```
User: "Print 'hello world' in python"
System: (empty or minimal)
```
If this works → issue is system prompt or model selection
If this fails → issue is API key or network

### Step 4: Check Browser Console
Open DevTools → Console and look for errors like:
- `401 Unauthorized` → Invalid API key
- `429 Too Many Requests` → Rate limited
- `500 Server Error` → OpenRouter issue
- Network timeout → Firewall/CORS issue

---

## Production Checklist (Before Deploying)

- [ ] System prompt is parameterized (not hardcoded)
- [ ] API key is from environment variable (not in code)
- [ ] Error handling for API failures
- [ ] Timeout set (30+ seconds for complex code)
- [ ] User prompts validated (min length, max length)
- [ ] Rate limiting implemented (if needed)
- [ ] Logging for debugging
- [ ] Test with multiple models before production
- [ ] Cache system prompts to reduce tokens
- [ ] Monitor API usage and costs
- [ ] Document which prompts work best for which tasks
