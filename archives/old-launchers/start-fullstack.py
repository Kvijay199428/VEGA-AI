#!/usr/bin/env python3
"""
AI Code Generator - Complete Launcher
Starts both backend and frontend servers.
"""

import os
import sys
import time
import subprocess
import webbrowser
from pathlib import Path
import signal

# Get the directory where this script is located
SCRIPT_DIR = Path(__file__).parent
BACKEND_DIR = SCRIPT_DIR / "backend"
FRONTEND_DIR = SCRIPT_DIR / "frontend"

# Configuration
BACKEND_PORT = int(os.environ.get("BACKEND_PORT", "9991"))
FRONTEND_PORT = int(os.environ.get("FRONTEND_PORT", "9992"))

# Process tracking
backend_process = None
frontend_process = None

def print_header():
    """Print startup header"""
    print("=" * 70)
    print("  AI Code Generator - Full Stack Launcher")
    print("=" * 70)
    print()

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print("\n\nShutting down servers...")
    
    if backend_process:
        print("Stopping backend...")
        backend_process.terminate()
        backend_process.wait()
    
    if frontend_process:
        print("Stopping frontend...")
        frontend_process.terminate()
        frontend_process.wait()
    
    print("All servers stopped. Goodbye!")
    sys.exit(0)

def start_backend():
    """Start the backend server"""
    global backend_process
    
    print("Starting Backend Server...")
    print(f"  URL: http://localhost:{BACKEND_PORT}")
    print(f"  API Docs: http://localhost:{BACKEND_PORT}/docs")
    print()
    
    # Set environment variable
    env = os.environ.copy()
    env["PORT"] = str(BACKEND_PORT)
    
    try:
        backend_process = subprocess.Popen(
            [sys.executable, "server.py"],
            cwd=BACKEND_DIR,
            env=env
        )
        
        # Wait a bit for backend to start
        time.sleep(2)
        
        if backend_process.poll() is None:
            print("✓ Backend server started successfully")
            return True
        else:
            print("✗ Backend server failed to start")
            return False
            
    except Exception as e:
        print(f"✗ Error starting backend: {e}")
        return False

def start_frontend():
    """Start the frontend server"""
    global frontend_process
    
    print()
    print("Starting Frontend Server...")
    print(f"  URL: http://localhost:{FRONTEND_PORT}")
    print()
    
    # Set environment variables
    env = os.environ.copy()
    env["PORT"] = str(FRONTEND_PORT)
    env["BROWSER"] = "none"
    
    try:
        frontend_process = subprocess.Popen(
            ["npm", "start"],
            cwd=FRONTEND_DIR,
            env=env,
            shell=True  # Required on Windows
        )
        
        # Wait for frontend to start
        print("Waiting for frontend to start (this may take 10-15 seconds)...")
        time.sleep(12)
        
        if frontend_process.poll() is None:
            print("✓ Frontend server started successfully")
            return True
        else:
            print("✗ Frontend server failed to start")
            return False
            
    except Exception as e:
        print(f"✗ Error starting frontend: {e}")
        return False

def open_browser():
    """Open browser to frontend"""
    url = f"http://localhost:{FRONTEND_PORT}"
    print()
    print(f"Opening browser to {url}...")
    webbrowser.open(url)

def main():
    """Main entry point"""
    print_header()
    
    # Register signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    
    # Check directories exist
    if not BACKEND_DIR.exists():
        print(f"✗ Backend directory not found: {BACKEND_DIR}")
        sys.exit(1)
    
    if not FRONTEND_DIR.exists():
        print(f"✗ Frontend directory not found: {FRONTEND_DIR}")
        sys.exit(1)
    
    # Start backend
    if not start_backend():
        print("\nFailed to start backend. Exiting.")
        sys.exit(1)
    
    # Start frontend
    if not start_frontend():
        print("\nFailed to start frontend. Stopping backend...")
        if backend_process:
            backend_process.terminate()
            backend_process.wait()
        sys.exit(1)
    
    # Open browser
    open_browser()
    
    # Show status
    print()
    print("=" * 70)
    print("  All servers are running!")
    print("=" * 70)
    print()
    print(f"  Backend:  http://localhost:{BACKEND_PORT}")
    print(f"  Frontend: http://localhost:{FRONTEND_PORT}")
    print(f"  API Docs: http://localhost:{BACKEND_PORT}/docs")
    print()
    print("  Press Ctrl+C to stop all servers")
    print("=" * 70)
    print()
    
    # Keep the script running
    try:
        while True:
            time.sleep(1)
            
            # Check if processes are still running
            if backend_process and backend_process.poll() is not None:
                print("\n✗ Backend server stopped unexpectedly!")
                signal_handler(None, None)
            
            if frontend_process and frontend_process.poll() is not None:
                print("\n✗ Frontend server stopped unexpectedly!")
                signal_handler(None, None)
                
    except KeyboardInterrupt:
        signal_handler(None, None)

if __name__ == "__main__":
    main()
