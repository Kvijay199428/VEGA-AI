# 🚀 AI Code Generator - Python Launchers Guide

## ✅ All Python Launcher Scripts Created!

You now have **3 Python launcher scripts**:

### 1. Backend Only
**File**: `app/backend/server.py`  
**Usage**: 
```bash
cd app/backend
python server.py
```
- Runs backend on port **9991**
- Includes auto-reload
- Shows API documentation URL

### 2. Frontend Only
**File**: `app/start-frontend.py`  
**Usage**:
```bash
cd app
python start-frontend.py
```
- Checks Node.js/npm installation
- Auto-installs dependencies if missing
- Runs frontend on port **9992**
- Auto-opens browser

### 3. Full Stack (Both Servers)
**File**: `app/start-fullstack.py`  
**Usage**:
```bash
cd app
python start-fullstack.py
```
- Starts backend first
- Then starts frontend
- Auto-opens browser
- Press Ctrl+C to stop both servers gracefully

---

## 🎯 Quick Start

**Easiest Way - Full Stack:**
```bash
cd app
python start-fullstack.py
```

This will:
1. ✓ Start backend on http://localhost:9991
2. ✓ Start frontend on http://localhost:9992
3. ✓ Open browser automatically
4. ✓ Handle graceful shutdown with Ctrl+C

---

## 📂 File Locations

```
AI-AGENT/
├── app/
│   ├── backend/
│   │   └── server.py (✅ Now directly executable!)
│   ├── start-frontend.py (✅ Frontend launcher)
│   └── start-fullstack.py (✅ Complete launcher)
└── PYTHON_LAUNCHERS.md (this file)
```

---

## ⚙️ Configuration

Both launchers read from environment variables:

### Backend (server.py)
```python
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = os.environ.get("PORT", "9991")
```

### Frontend (start-frontend.py)
```python
FRONTEND_PORT = os.environ.get("FRONTEND_PORT", "9992")
BACKEND_PORT = os.environ.get("BACKEND_PORT", "9991")
AUTO_OPEN_BROWSER = os.environ.get("AUTO_OPEN_BROWSER", "true")
```

---

## 🔧 Advanced Usage

### Custom Ports
```bash
# Backend on different port
cd app/backend
PORT=8000 python server.py

# Frontend on different port  
cd app
FRONTEND_PORT=3000 python start-frontend.py

# Full stack with custom ports
cd app
BACKEND_PORT=8000 FRONTEND_PORT=3000 python start-fullstack.py
```

### Disable Auto Browser
```bash
cd app
AUTO_OPEN_BROWSER=false python start-frontend.py
```

---

## ✨ Features

### server.py (Backend)
- ✅ Direct execution with `python server.py`
- ✅ Auto-reload on code changes
- ✅ Configurable host/port via environment
- ✅ Proper logging with startup info
- ✅ No deprecation warnings!

### start-frontend.py
- ✅ Checks Node.js/npm prerequisites
- ✅ Auto-installs dependencies if missing
- ✅ Configurable ports
- ✅ Auto-opens browser (optional)
- ✅ Colored output and status messages

### start-fullstack.py
- ✅ Manages both servers
- ✅ Graceful shutdown with Ctrl+C
- ✅ Process monitoring
- ✅ Auto browser launch
- ✅ Comprehensive status display

---

## 🐛 Troubleshooting

**"Module not found" errors:**
```bash
cd app/backend
pip install -r requirements.txt
```

**Frontend won't start:**
```bash
cd app/frontend
npm install --legacy-peer-deps
```

**Port already in use:**
```bash
# Use different ports
cd app
BACKEND_PORT=8000 FRONTEND_PORT=3000 python start-fullstack.py
```

---

## 💡 Tips

1. **Development**: Use `start-fullstack.py` for daily development
2. **Backend Only**: Use `server.py` when working on API
3. **Frontend Only**: Use `start-frontend.py` when working on UI
4. **Production**: Don't use these scripts - use proper deployment tools

---

**Ready to code! 🎉**
