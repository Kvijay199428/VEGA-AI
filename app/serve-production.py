#!/usr/bin/env python3
"""
Production Frontend Server
Serves the built React application.
"""

import http.server
import socketserver
import os
from pathlib import Path

PORT = 9992
DIRECTORY = Path(__file__).parent / "frontend" / "build"

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIRECTORY), **kwargs)
    
    def end_headers(self):
        # Add CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', '*')
        self.send_header('Access-Control-Allow-Headers', '*')
        super().end_headers()
    
    def do_GET(self):
        # For React Router - serve index.html for all non-static routes
        path = self.path.split('?')[0]  # Remove query params
        file_path = DIRECTORY / path.lstrip('/')
        
        # If file doesn't exist and it's not a static file, serve index.html
        if not file_path.exists() and not path.startswith('/static'):
            self.path = '/index.html'
        
        return super().do_GET()

if __name__ == "__main__":
    # Don't change directory - use absolute paths instead
    
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print("=" * 60)
        print("  VEGA AI - Production Frontend Server")
        print("=" * 60)
        print(f"\nServing at: http://localhost:{PORT}")
        print(f"Directory: {DIRECTORY}")
        print("\nPress Ctrl+C to stop\n")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            httpd.shutdown()
