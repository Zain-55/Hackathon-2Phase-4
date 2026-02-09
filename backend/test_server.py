import os
import sys
import logging

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set the API key for testing
os.environ['GEMINI_API_KEY'] = 'AIzaSyBCmC3i9cTvrv-THyFcQIsIGmBXb0-VTGc'

print("Starting server test...")

try:
    # Import the main app
    from main import app
    print("Successfully imported main app")
    
    # Import uvicorn
    import uvicorn
    print("Successfully imported uvicorn")
    
    # Try to run the server
    print("Attempting to start server...")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()