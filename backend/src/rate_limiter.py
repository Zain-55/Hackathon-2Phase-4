import time
from collections import defaultdict, deque
from typing import Dict, Deque
import threading
from fastapi import HTTPException, status
from functools import wraps

# Global rate limiter instance
rate_limiter = None


class RateLimiter:
    def __init__(self):
        self.requests: Dict[str, Deque[float]] = defaultdict(deque)
        self.lock = threading.Lock()

    def is_allowed(self, identifier: str, max_requests: int, window_seconds: int) -> bool:
        """
        Check if the request is allowed based on rate limits.

        Args:
            identifier: Unique identifier for the client (e.g., IP address or user ID)
            max_requests: Maximum number of requests allowed
            window_seconds: Time window in seconds

        Returns:
            bool: True if request is allowed, False otherwise
        """
        with self.lock:
            now = time.time()
            requests = self.requests[identifier]

            # Remove requests that are outside the current window
            while requests and requests[0] <= now - window_seconds:
                requests.popleft()

            # Check if the number of requests is within the limit
            if len(requests) >= max_requests:
                return False

            # Add the current request timestamp
            requests.append(now)
            return True


def rate_limit(max_requests: int, window_seconds: int, per_user: bool = False):
    """
    Decorator to rate limit API endpoints.

    Args:
        max_requests: Maximum number of requests allowed
        window_seconds: Time window in seconds
        per_user: Whether to apply rate limit per user (using user ID) or per IP
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract identifier (IP address or user ID)
            request = kwargs.get('request') or next((arg for arg in args if hasattr(arg, 'client')), None)
            if not request:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Request object not found"
                )

            identifier = request.client.host
            if per_user and 'current_user' in kwargs:
                identifier = kwargs['current_user'].id

            if not rate_limiter.is_allowed(identifier, max_requests, window_seconds):
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Maximum {max_requests} requests per {window_seconds} seconds."
                )

            return await func(*args, **kwargs)
        return wrapper
    return decorator


# Initialize global rate limiter
rate_limiter = RateLimiter()