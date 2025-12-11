#!/usr/bin/env python3
"""
Frontend Launcher Script
Starts the React development server for the AI Code Generator frontend.
"""

import os
import sys
import time
import subprocess
import webbrowser
from pathlib import Path

# Get the directory where this script is located
SCRIPT_DIR = Path(__file__).parent
FRONTEND_DIR = SCRIPT_DIR / "frontend"

# Configuration
FRONTEND_PORT = int(os.environ.get("FRONTEND_PORT", "9992"))
BACKEND_PORT = int(os.environ.get("BACKEND_PORT", "9991"))
AUTO_OPEN_BROWSER = os.environ.get("AUTO_OPEN_BROWSER", "true").lower() == "true"

def print_header():
    """Print startup header"""
    print("=" * 60)
    print("  AI Code Generator - Frontend Launcher")
    print("=" * 60)
    print()

def check_node_installed():
    """Check if Node.js is installed"""
    try:
        result = subprocess.run(
            ["node", "--version"],
            capture_output=True,
            text=True,
            check=True
        )
        version = result.stdout.strip()
        print(f"✓ Node.js {version} detected")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("✗ Node.js not found. Please install Node.js first.")
        print("  Download from: https://nodejs.org/")
        return False

def check_npm_installed():
    """Check if npm is installed"""
    try:
        # On Windows, need shell=True to find npm.cmd
        result = subprocess.run(
            ["npm", "--version"],
            capture_output=True,
            text=True,
            check=True,
            shell=True  # Required on Windows to find npm
        )
        version = result.stdout.strip()
        print(f"✓ npm {version} detected")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("✗ npm not found. Please install npm first.")
        print("  Note: On Windows, you may need to restart your terminal after installing Node.js")
        return False

def check_dependencies_installed():
    """Check if node_modules exists"""
    node_modules = FRONTEND_DIR / "node_modules"
    if node_modules.exists():
        print(f"✓ Dependencies found in {node_modules}")
        return True
    else:
        print(f"✗ Dependencies not found. Installing...")
        return False

def install_dependencies():
    """Install npm dependencies"""
    print()
    print("Installing frontend dependencies (this may take a few minutes)...")
    print()
    
    try:
        subprocess.run(
            ["npm", "install", "--legacy-peer-deps"],
            cwd=FRONTEND_DIR,
            check=True,
            shell=True  # Required on Windows
        )
        print()
        print("✓ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install dependencies: {e}")
        return False

def open_browser():
    """Open browser to frontend URL"""
    url = f"http://localhost:{FRONTEND_PORT}"
    print()
    print(f"Opening browser to {url}...")
    time.sleep(3)  # Wait for server to start
    webbrowser.open(url)

def start_frontend():
    """Start the React development server"""
    print()
    print(f"Backend URL: http://localhost:{BACKEND_PORT}")
    print(f"Frontend URL: http://localhost:{FRONTEND_PORT}")
    print()
    print("Starting React development server...")
    print("Press Ctrl+C to stop the server")
    print()
    
    # Set environment variable for port
    env = os.environ.copy()
    env["PORT"] = str(FRONTEND_PORT)
    env["BROWSER"] = "none"  # Prevent npm from auto-opening browser
    
    try:
        # Start npm in a subprocess (shell=True required on Windows)
        process = subprocess.Popen(
            ["npm", "start"],
            cwd=FRONTEND_DIR,
            env=env,
            shell=True  # Required on Windows to find npm
        )
        
        # Open browser after delay if enabled
        if AUTO_OPEN_BROWSER:
            open_browser()
        
        # Wait for the process
        process.wait()
        
    except KeyboardInterrupt:
        print()
        print("Shutting down frontend server...")
        process.terminate()
        process.wait()
        print("Frontend server stopped.")
    except Exception as e:
        print(f"Error starting frontend: {e}")
        return False
    
    return True

def main():
    """Main entry point"""
    print_header()
    
    # Check if frontend directory exists
    if not FRONTEND_DIR.exists():
        print(f"✗ Frontend directory not found: {FRONTEND_DIR}")
        print("  Please ensure the frontend directory exists.")
        sys.exit(1)
    
    # Change to frontend directory
    os.chdir(FRONTEND_DIR)
    print(f"Working directory: {FRONTEND_DIR}")
    print()
    
    # Check prerequisites
    if not check_node_installed():
        sys.exit(1)
    
    if not check_npm_installed():
        sys.exit(1)
    
    # Check and install dependencies if needed
    if not check_dependencies_installed():
        if not install_dependencies():
            sys.exit(1)
    
    # Start the frontend
    print()
    if not start_frontend():
        sys.exit(1)

if __name__ == "__main__":
    main()
