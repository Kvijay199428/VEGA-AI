# Frontend AJV Module Error - Solution

## Problem
The frontend fails to start with:
```
Error: Cannot find module 'ajv/dist/compile/codegen'
```

## Root Cause
Version mismatch between `ajv` and `ajv-keywords` packages. The installed `ajv` version doesn't have the `dist/compile/codegen` module that `ajv-keywords` expects.

## Solution

### Option 1: Install Correct AJV Version (Recommended)
```bash
cd app\frontend
npm install ajv@^8.0.0 --save-dev --legacy-peer-deps
npm start
```

### Option 2: Use Batch Script Launcher Instead
The `.bat` scripts work because they don't have the same path resolution issues:

```bash
cd app\frontend
.\start-frontend.bat
```

### Option 3: Downgrade Node.js
Node.js v24 might have compatibility issues with some packages. Try Node.js v20 LTS:
- Download from: https://nodejs.org/
- Install Node.js v20.x.x LTS
- Then reinstall dependencies

### Option 4: Alternative - Use Vite Instead of CRA
If the issue persists, consider migrating to Vite (modern, faster alternative):
```bash
npm create vite@latest frontend-new -- --template react
```

## Current Workaround

**Use the batch launcher for now:**
```bash
cd app\backend
python server.py
```

Then in another terminal:
```bash
cd app\frontend
start-frontend.bat
```

This avoids the Python subprocess issues and works reliably on Windows.

## Status
- ✅ Backend: Working (port 9991)
- ⚠️ Frontend: Use `.bat` launcher until ajv is fixed
- 📝 Next: Will try ajv@8.0.0 installation

## Files
- Backend launcher: `app/backend/server.py` (run with `python server.py`)
- Frontend launcher: `app/frontend/start-frontend.bat` (double-click or run in cmd)
