import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env file
load_dotenv()

# Get the API key from environment
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("No API key found in environment variables GEMINI_API_KEY or GOOGLE_API_KEY")
else:
    print(f"Found API key: {api_key[:10]}...{api_key[-5:]}")
    
    try:
        # Configure the Gemini API
        genai.configure(api_key=api_key)
        print("[SUCCESS] API configured successfully")
        
        # Initialize the model
        model = genai.GenerativeModel('gemini-pro')
        print("[SUCCESS] Model initialized successfully")
        
        # Create a simple prompt
        prompt = "Say hello in a friendly way."
        
        print("Making API call...")
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=50,
                temperature=0.7,
            ),
            safety_settings=[
                {
                    "category": "HARM_CATEGORY_HARASSMENT",
                    "threshold": "BLOCK_NONE"
                },
                {
                    "category": "HARM_CATEGORY_HATE_SPEECH",
                    "threshold": "BLOCK_NONE"
                },
                {
                    "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    "threshold": "BLOCK_NONE"
                },
                {
                    "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                    "threshold": "BLOCK_NONE"
                },
            ],
            request_options={"timeout": 30}
        )
        
        print(f"[SUCCESS] API call successful! Response: {response.text}")
        
    except Exception as e:
        print(f"[ERROR] Error during API call: {e}")
        import traceback
        traceback.print_exc()