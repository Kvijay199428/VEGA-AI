#!/usr/bin/env python3
"""
Frontend Dependency Repair Script
Fixes the missing ajv/dist/compile/codegen error by reinstalling dependencies.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

FRONTEND_DIR = Path(__file__).parent / "frontend"

def print_header():
    print("=" * 70)
    print("  Frontend Dependency Repair Tool")
    print("=" * 70)
    print()

def remove_node_modules():
    """Remove node_modules directory"""
    node_modules = FRONTEND_DIR / "node_modules"
    package_lock = FRONTEND_DIR / "package-lock.json"
    
    print("Cleaning up old dependencies...")
    
    if node_modules.exists():
        print(f"  Removing {node_modules}...")
        try:
            shutil.rmtree(node_modules)
            print("  ✓ node_modules removed")
        except Exception as e:
            print(f"  ✗ Error removing node_modules: {e}")
            return False
    else:
        print("  ✓ node_modules not found (already clean)")
    
    if package_lock.exists():
        print(f"  Removing {package_lock}...")
        try:
            package_lock.unlink()
            print("  ✓ package-lock.json removed")
        except Exception as e:
            print(f"  ✗ Error removing package-lock.json: {e}")
            return False
    else:
        print("  ✓ package-lock.json not found (already clean)")
    
    print()
    return True

def install_dependencies():
    """Install npm dependencies fresh"""
    print("Installing dependencies (this will take 2-3 minutes)...")
    print("Using --legacy-peer-deps to resolve conflicts...")
    print()
    
    try:
        result = subprocess.run(
            ["npm", "install", "--legacy-peer-deps"],
            cwd=FRONTEND_DIR,
            shell=True,
            check=True
        )
        print()
        print("✓ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print()
        print(f"✗ Installation failed: {e}")
        return False

def main():
    print_header()
    
    if not FRONTEND_DIR.exists():
        print(f"✗ Frontend directory not found: {FRONTEND_DIR}")
        sys.exit(1)
    
    print(f"Working in: {FRONTEND_DIR}")
    print()
    
    # Step 1: Remove old dependencies
    if not remove_node_modules():
        print("\nFailed to clean up old dependencies.")
        sys.exit(1)
    
    # Step 2: Reinstall
    if not install_dependencies():
        print("\nFailed to install dependencies.")
        print("\nTry manually:")
        print(f"  cd {FRONTEND_DIR}")
        print("  npm install --legacy-peer-deps")
        sys.exit(1)
    
    print()
    print("=" * 70)
    print("  Repair Complete!")
    print("=" * 70)
    print()
    print("You can now start the frontend:")
    print("  python .\\start-frontend.py")
    print()

if __name__ == "__main__":
    main()
