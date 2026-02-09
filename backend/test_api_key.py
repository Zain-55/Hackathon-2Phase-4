import requests
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get the API key from environment
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("No API key found in environment variables GEMINI_API_KEY or GOOGLE_API_KEY")
else:
    print(f"Testing API key: {api_key[:10]}...{api_key[-5:]}")  # Show partial key for security

    # Test the API key by making a simple request to list models
    test_url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    
    try:
        response = requests.get(test_url, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text[:500]}...")  # Print first 500 chars
        
        if response.status_code == 200:
            print("\n✓ API key is valid and working!")
        else:
            print(f"\n✗ API key validation failed with status {response.status_code}")
            print("This could mean:")
            print("1. The API key is not enabled for the Gemini API in Google Cloud Console")
            print("2. Billing is not set up for your Google Cloud project")
            print("3. The API key is invalid")
            print("4. Network connectivity issues")
    except Exception as e:
        print(f"Error making request: {e}")