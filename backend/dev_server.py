#!/usr/bin/env python3
"""
Development startup script that skips create_all during startup for Neon DB issues
Use this when Neon compute is suspended and you need to start the server quickly.
"""

import uvicorn
from dotenv import load_dotenv

load_dotenv()

# Set environment variable to skip table creation on startup
import os
os.environ['SKIP_TABLE_CREATION_ON_STARTUP'] = '1'

def run_dev_server():
    print("Starting development server with table creation skipped...")
    print("Note: Tables will be created on first API request or manually in Neon console")

    # Import the app after setting the environment variable
    from src.main import app

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        reload=False  # Changed to False to avoid import string issue
    )

if __name__ == "__main__":
    run_dev_server()