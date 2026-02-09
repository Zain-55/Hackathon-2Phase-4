from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session
from ..database import get_session
from typing import Dict, Any
import logging
import os
import google.generativeai as genai
from fastapi.responses import JSONResponse
import asyncio
import requests
from dotenv import load_dotenv
from google.api_core.exceptions import ResourceExhausted

# Load environment variables from .env file
load_dotenv()

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/chat")
async def chat(request: Request, session: Session = Depends(get_session)):
    """
    Chat endpoint that processes user messages and returns AI responses.
    This integrates with Google Gemini API with retry logic for rate limiting.
    """
    try:
        data = await request.json()
        user_message = data.get("message", "").strip()

        logger.info(f"Received chat message: {user_message}")

        if not user_message:
            raise HTTPException(status_code=400, detail="Message is required")

        # Check for Google Gemini API key
        gemini_api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not gemini_api_key:
            logger.warning("No Gemini API key found")
            return {"response": "❌ No Gemini API key configured. Please set GEMINI_API_KEY in .env"}

        # Retry configuration for rate limiting
        MAX_RETRIES = 3
        RETRY_DELAYS = [5, 10, 15]  # seconds

        for retry_attempt in range(MAX_RETRIES):
            try:
                genai.configure(api_key=gemini_api_key)
                model = genai.GenerativeModel('gemini-pro')

                # 🔴 IMPROVED PROMPT: Parse commands instead of generic response
                # Commands: "add task X", "delete task N", "mark task N complete", "show tasks", "edit task N to X"
                prompt = """You are a task management assistant. Parse the user's command and respond ONLY with the action result.

Commands you understand:
- "add task [name]" → respond: "✓ Task added: [name]"
- "delete task [number]" → respond: "✓ Task [number] deleted"
- "mark task [number] complete" → respond: "✓ Task [number] marked complete"
- "complete task [number]" → respond: "✓ Task [number] marked complete"
- "show tasks" or "list tasks" → respond: "Tasks listed in app" (user will see in UI)
- "edit task [number] to [new name]" → respond: "✓ Task [number] updated to [new name]"
- For questions about app → respond briefly (1-2 sentences max)

IMPORTANT: Always be concise. No fluff. Just the action result.

User command: {user_message}""".format(user_message=user_message)

                import time
                start_time = time.time()

                response = model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        max_output_tokens=100,  # Reduced for faster response
                        temperature=0.3,  # Lower for more consistent output
                    ),
                    safety_settings=[
                        {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
                        {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
                        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
                        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
                    ],
                    request_options={"timeout": 30}
                )

                elapsed = time.time() - start_time
                logger.info(f"Gemini API call succeeded in {elapsed:.2f}s (attempt {retry_attempt + 1})")

                ai_response = response.text.strip()
                if not ai_response:
                    ai_response = "✓ Command processed"

                return {"response": ai_response}

            except Exception as api_error:
                error_msg = str(api_error).lower()
                is_rate_limit = any(keyword in error_msg for keyword in [
                    "quota", "rate limit", "429", "resource exhausted", "too many", "overloaded"
                ])

                if is_rate_limit and retry_attempt < MAX_RETRIES - 1:
                    # Wait and retry
                    wait_seconds = RETRY_DELAYS[retry_attempt]
                    logger.warning(f"Rate limit detected. Waiting {wait_seconds}s before retry {retry_attempt + 2}/{MAX_RETRIES}")
                    await asyncio.sleep(wait_seconds)
                    continue
                else:
                    # Final error
                    logger.error(f"Gemini API error (final): {str(api_error)}", exc_info=True)

                    if is_rate_limit:
                        return {"response": "⏳ AI service is busy. Please try again in a moment."}
                    else:
                        return {"response": f"❌ Error: {str(api_error)[:50]}"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)[:100]}")


@router.get("/chat/health")
async def chat_health():
    """
    Health check for the chat endpoint
    """
    return {"status": "chat endpoint is running"}