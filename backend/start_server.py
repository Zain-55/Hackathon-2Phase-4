#!/usr/bin/env python
"""
Startup script to fix bcrypt/passlib compatibility before importing the main application
"""

# Apply the bcrypt patch before importing anything else
import sys
import os

# Add the src directory to the path
src_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
sys.path.insert(0, src_dir)

# Import and apply the patch
from bcrypt_patch import *  # noqa: F401, F403

# Set up the application after the patch is applied
from src.main import app

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000, reload=False)