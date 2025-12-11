"# OpenRouter API Integration Setup Guide

This application now includes a Settings page where users can configure their OpenRouter API key to access multiple AI models.

## 🚀 Quick Start

### Step 1: Get Your OpenRouter API Key

1. Visit [OpenRouter.ai](https://openrouter.ai)
2. Sign up or log in to your account
3. Navigate to the **API Keys** section
4. Create a new API key
5. Copy the API key (starts with `sk-or-v1-...`)

### Step 2: Configure the API Key

1. Open the application
2. Click **Settings** in the top navigation
3. Paste your OpenRouter API key in the input field
4. Click **Test Connection** to verify it works (optional but recommended)
5. Click **Save Key** to store it securely

### Step 3: Start Using AI Models

Once configured, your application can now access these free models:
- **Llama 4 Maverick (400B)** - For complex reasoning
- **Llama 4 Scout (109B)** - For medium tasks
- **Claude 3.5 Sonnet** - For nuanced decisions
- **Gemini Pro 1.5** - For fast responses

---

## 🔒 Security Features

### Encryption
- API keys are encrypted using **Fernet encryption** before storage
- Encryption key is stored in backend environment variables
- Only masked versions are displayed in the UI (e.g., `sk-or-...xyz`)

### Storage
- Keys are stored in MongoDB with encryption
- No plaintext keys are ever stored
- Can be deleted at any time from the Settings page

---

## 🛠️ Developer Usage

### Backend: Retrieving the API Key

Use the helper function in your backend code:

```python
from utils import get_openrouter_api_key
from motor.motor_asyncio import AsyncIOMotorClient
import os

# Get database connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Retrieve the API key
api_key = await get_openrouter_api_key(db)

if api_key:
    # Use the API key with OpenRouter
    from openai import AsyncOpenAI
    
    client = AsyncOpenAI(
        api_key=api_key,
        base_url=\"https://openrouter.ai/api/v1\"
    )
    
    response = await client.chat.completions.create(
        model=\"meta-llama/llama-4-scout:free\",
        messages=[{\"role\": \"user\", \"content\": \"Hello!\"}]
    )
else:
    print(\"No API key configured. Please add one in Settings.\")
```

### Check if Key Exists

```python
from utils import validate_openrouter_key_exists

if await validate_openrouter_key_exists(db):
    print(\"API key is configured\")
else:
    print(\"No API key found\")
```

---

## 📡 API Endpoints

### Save/Update API Key
```bash
POST /api/settings/openrouter-key
Content-Type: application/json

{
  \"api_key\": \"sk-or-v1-...\"
}
```

### Get API Key Status (Masked)
```bash
GET /api/settings/openrouter-key
```

Response:
```json
{
  \"exists\": true,
  \"masked_key\": \"sk-or-...xyz\",
  \"created_at\": \"2025-12-09T09:17:16.039766Z\",
  \"updated_at\": \"2025-12-09T09:17:16.039766Z\"
}
```

### Delete API Key
```bash
DELETE /api/settings/openrouter-key
```

### Test API Key
```bash
POST /api/settings/test-openrouter-key
Content-Type: application/json

{
  \"api_key\": \"sk-or-v1-...\"
}
```

Response:
```json
{
  \"success\": true,
  \"message\": \"API key is valid and working!\",
  \"model_tested\": \"meta-llama/llama-4-scout:free\"
}
```

---

## 🎨 Frontend Components

### Settings Page
- Location: `/app/frontend/src/pages/Settings.js`
- Route: `/settings`
- Features:
  - Password-masked input field
  - Toggle visibility button
  - Save, Test, and Delete buttons
  - Toast notifications for feedback
  - Masked key display when saved
  - Instructions for getting API key
  - List of available free models

### Header Navigation
- Location: `/app/frontend/src/components/Header.js`
- Features:
  - Home and Settings navigation
  - Active route highlighting

### API Service
- Location: `/app/frontend/src/services/api.js`
- Exports: `settingsApi` with methods for all API operations

---

## 🔧 Environment Variables

### Backend (.env)
```env
MONGO_URL=\"mongodb://localhost:27017\"
DB_NAME=\"test_database\"
CORS_ORIGINS=\"*\"
ENCRYPTION_KEY=\"your-secret-encryption-key-change-in-production\"
```

**Important:** Change `ENCRYPTION_KEY` to a secure random string in production!

### Generate a Secure Encryption Key
```python
import secrets
print(secrets.token_urlsafe(32))
```

---

## 🧪 Testing

### Manual Testing
1. Save an API key in Settings
2. Verify it appears with masking
3. Test the connection
4. Reload the page - key should persist
5. Delete the key
6. Verify it's removed

### API Testing with cURL
```bash
# Save a key
curl -X POST http://localhost:8001/api/settings/openrouter-key \
  -H \"Content-Type: application/json\" \
  -d '{\"api_key\": \"sk-or-test-key-123\"}'

# Get key status
curl -X GET http://localhost:8001/api/settings/openrouter-key

# Test connection (requires valid key)
curl -X POST http://localhost:8001/api/settings/test-openrouter-key \
  -H \"Content-Type: application/json\" \
  -d '{\"api_key\": \"your-real-key-here\"}'

# Delete key
curl -X DELETE http://localhost:8001/api/settings/openrouter-key
```

---

## 📚 Available OpenRouter Models

### Free Models (No cost)
1. **meta-llama/llama-4-maverick:free**
   - Parameters: 400B
   - Context: 256K tokens
   - Best for: Complex reasoning, architecture decisions

2. **meta-llama/llama-4-scout:free**
   - Parameters: 109B
   - Context: 512K tokens
   - Best for: Standard web apps, APIs

3. **anthropic/claude-3.5-sonnet**
   - Context: 200K tokens
   - Best for: Documentation, nuanced decisions

4. **google/gemini-pro-1.5**
   - Context: 1M tokens
   - Best for: Fast responses, simple tasks

### Usage Example
```python
from openai import AsyncOpenAI

client = AsyncOpenAI(
    api_key=your_api_key,
    base_url=\"https://openrouter.ai/api/v1\"
)

# Choose a model based on complexity
response = await client.chat.completions.create(
    model=\"meta-llama/llama-4-scout:free\",  # Change model as needed
    messages=[
        {\"role\": \"system\", \"content\": \"You are a helpful coding assistant.\"},
        {\"role\": \"user\", \"content\": \"Generate a React component for a login form\"}
    ],
    max_tokens=2000,
    temperature=0.7
)

print(response.choices[0].message.content)
```

---

## 🆘 Troubleshooting

### \"Invalid API key\" error
- Verify you copied the complete key from OpenRouter
- Make sure the key starts with `sk-or-v1-`
- Check if the key is still active on OpenRouter dashboard

### \"Connection test failed\"
- Check your internet connection
- Verify OpenRouter service status
- Try generating a new API key

### Key not persisting
- Verify MongoDB is running: `sudo supervisorctl status mongodb`
- Check backend logs: `tail -f /var/log/supervisor/backend.err.log`
- Ensure MONGO_URL is correctly configured

### Encryption errors
- Verify ENCRYPTION_KEY is set in backend/.env
- Don't change ENCRYPTION_KEY after storing keys (they won't decrypt)
- If you must change it, delete and re-add all keys

---

## 🔄 Future Enhancements

Potential additions for the Settings page:
- [ ] Default model selection
- [ ] Temperature and max_tokens defaults
- [ ] Multiple API key support (per-user)
- [ ] API usage statistics
- [ ] Rate limiting configuration
- [ ] Model preference ordering
- [ ] Custom system prompts

---

## 📝 License & Credits

Built with:
- **FastAPI** - Backend framework
- **React** - Frontend framework
- **MongoDB** - Database
- **OpenRouter** - AI model gateway
- **Radix UI** - UI components
- **Tailwind CSS** - Styling
- **Cryptography** - Encryption library

For more information about OpenRouter, visit: https://openrouter.ai/docs
"