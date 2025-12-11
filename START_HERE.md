# 🚀 AI Code Generator - Quick Start Guide

## ✅ All Issues Fixed!

1. ✅ **Backend port changed** to **9991**
2. ✅ **Frontend port changed** to **9992**
3. ✅ **Deprecation warning fixed** - Replaced `@app.on_event` with modern `lifespan` handler
4. ✅ **Launcher scripts created** for easy startup

---

## 📂 Launcher Scripts Created

### Backend Launchers (Port 9991)
- **Batch**: `app/backend/start-backend.bat`
- **PowerShell**: `app/backend/start-backend.ps1`

### Frontend Launchers (Port 9992)
- **Batch**: `app/frontend/start-frontend.bat`  
- **PowerShell**: `app/frontend/start-frontend.ps1`

---

## 🎯 How to Start

### Method 1: Double-Click (Easiest)

1. **Start Backend**: Double-click `app/backend/start-backend.bat`
2. **Start Frontend**: Double-click `app/frontend/start-frontend.bat`

The frontend launcher will automatically open your browser to http://localhost:9992

### Method 2: From Terminal

#### Backend (Terminal 1):
```bash
cd app\backend
.\start-backend.bat
# Or: python -m uvicorn server:app --host 127.0.0.1 --port 9991 --reload
```

#### Frontend (Terminal 2):
```bash
cd app\frontend
.\start-frontend.bat
# Or: npm start
```

---

## 🌐 Access URLs

- **Frontend**: http://localhost:9992
- **Backend API**: http://localhost:9991
- **API Docs**: http://localhost:9991/docs

---

## ✨ What Was Fixed

### 1. Deprecation Warning
**Before:**
```python
@app.on_event("shutdown")  # ❌ Deprecated
async def shutdown_db_client():
    client.close()
```

**After:**
```python
@asynccontextmanager  # ✅ Modern approach
async def lifespan(app: FastAPI):
    # Startup code
    yield
    # Shutdown code
```

### 2. Port Configuration
- **Backend**: Changed from 8001 → **9991**
- **Frontend**: Changed from 3000 → **9992**

### 3. Environment Files Updated
- `app/backend/.env` - CORS updated to http://localhost:9992
- `app/frontend/.env` - Backend URL set to http://localhost:9991, PORT=9992

---

## 📝 Configuration Files

### Backend `.env`
```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=test_database
CORS_ORIGINS=http://localhost:9992
ENCRYPTION_KEY=your-secret-encryption-key-change-in-production
```

### Frontend `.env`
```env
REACT_APP_BACKEND_URL=http://localhost:9991
PORT=9992
```

---

## 🔍 Verification

After starting both servers, verify:

1. **Backend Health Check**:
   ```bash
   curl http://localhost:9991/api/
   ```

2. **Frontend**: Open browser to http://localhost:9992

3. **API Documentation**: http://localhost:9991/docs

---

## 💡 Tips

- **Backend auto-reloads** when you modify Python files (via `--reload`)
- **Frontend hot-reloads** when you modify React files
- **MongoDB optional** - Server runs without it (logs warning)
- **OpenRouter API key** - Configure in Settings page when ready

---

## 🐛 Troubleshooting

**Port already in use?**
```bash
# Check what's using the port
netstat -ano | findstr :9991
netstat -ano | findstr :9992
```

**Python module errors?**
```bash
cd app\backend
pip install -r requirements.txt
```

**npm errors?**
```bash
cd app\frontend
npm install --legacy-peer-deps
```

---

## 📚 Project Structure

```
AI-AGENT/
├── app/
│   ├── backend/
│   │   ├── server.py (✅ Fixed deprecation)
│   │   ├── start-backend.bat (✅ Port 9991)
│   │   ├── start-backend.ps1
│   │   └── .env (✅ Updated)
│   └── frontend/
│       ├── start-frontend.bat (✅ Auto-launch browser)
│       ├── start-frontend.ps1
│       └── .env (✅ Updated)
└── START_HERE.md (this file)
```

---

**Ready to launch! 🚀** Just double-click the launcher scripts!
