import logging
from uuid import uuid4
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from jose import jwt, JWTError

from app.core.config import settings


# Public routes that don't require authentication
PUBLIC_ROUTES = [
    "/api/auth/login",
    "/api/v1/auth/register",
    "/api/docs",
    "/api/openapi.json",
    "/health",
    "/",
]

# Route prefixes that don't require authentication
PUBLIC_PREFIXES = [
    "/api/docs",
    "/api/openapi",
]

logger = logging.getLogger(__name__) 
class AuthenticationMiddleware(BaseHTTPMiddleware):
    """Middleware to check JWT token before processing protected requests."""
    
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        logger.info(f"Request path: {path}")
        
        # Skip authentication for public routes
        if self._is_public_route(path):
            return await call_next(request)
        
        # Get authorization header
        auth_header = request.headers.get("Authorization")
        
        if not auth_header:
            return JSONResponse(
                status_code=401,
                content={"detail": "Missing authentication token"},
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Check Bearer token format
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return JSONResponse(
                status_code=401,
                content={"detail": "Invalid authentication token format"},
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        token = parts[1]
        
        # Validate JWT token
        try:
            payload = jwt.decode(
                token, 
                settings.SECRET_KEY, 
                algorithms=[settings.ALGORITHM]
            )
            # Attach user email to request state
            request.state.user_email = payload.get("sub")
        except JWTError as e:
            return JSONResponse(
                status_code=401,
                content={"detail": f"Invalid or expired token: {str(e)}"},
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return await call_next(request)
    
    def _is_public_route(self, path: str) -> bool:
        """Check if the path is a public route that doesn't require auth."""
        # Check exact matches
        if path in PUBLIC_ROUTES:
            return True
        
        # Check prefixes
        for prefix in PUBLIC_PREFIXES:
            if path.startswith(prefix):
                return True
        
        return False


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path_parts = request.url.path.strip("/").split("/")

        # Safely grab the 3rd part: /api/v1/<service>
        service_tag = f"{path_parts[2]}:" if len(path_parts) > 2 else ""

        request_id = f"{service_tag}{uuid4()}"
        request.state.request_id = request_id

        response = await call_next(request)
        return response
