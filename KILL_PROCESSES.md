# How to Kill Duplicate Process on Windows

## Problem
Port 9992 is already in use because multiple frontend instances are running.

## Solution

### Option 1: Find and Kill Process by Port
```powershell
# Find process using port 9992
netstat -ano | findstr :9992

# This will show something like:
# TCP    0.0.0.0:9992           0.0.0.0:0              LISTENING       12345

# Kill the process (replace 12345 with actual PID)
taskkill /PID 12345 /F
```

### Option 2: Kill All Node Processes
```powershell
taskkill /IM node.exe /F
```

### Option 3: Use Task Manager
1. Press `Ctrl+Shift+Esc` to open Task Manager
2. Go to "Details" tab
3. Find all `node.exe` processes
4. Right-click → End Task

## After Killing Processes

Start fresh:
```bash
cd app
python start-frontend.py
```

Or use the batch file:
```bash
cd app\frontend
start-frontend.bat
```

## Prevention

Only run ONE frontend launcher at a time:
- ✅ Use EITHER `python start-frontend.py` OR `start-frontend.bat`
- ❌ DON'T run both simultaneously
- ❌ DON'T run `npm start` manually if using launchers
