"""Security Middleware for Darwin API"""

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable
import time
from collections import defaultdict, deque
import logging

logger = logging.getLogger(__name__)


class PublicAccessMiddleware(BaseHTTPMiddleware):
    """
    Middleware para controlar acesso público via Cloudflare

    Permite apenas endpoints seguros para acesso externo:
    - /api/v1/custom-gpt/* (Custom GPT com autenticação)
    - /health (health check público)
    - /docs, /openapi.json (documentação)

    Bloqueia todo o resto quando acessado de fora (via Cloudflare)
    """

    ALLOWED_PUBLIC_PATHS = [
        "/health",
        "/docs",
        "/openapi.json",
        "/redoc",
        "/api/v1/custom-gpt",
        "/api/v1/mcp",
        "/api/v1/plugins",  # Public - full access
        "/oauth",  # OAuth endpoints
        "/.well-known",  # OAuth discovery
    ]

    LOCALHOST_IPS = ["127.0.0.1", "localhost", "::1"]

    async def dispatch(self, request: Request, call_next: Callable):
        # Get client IP
        client_ip = request.client.host if request.client else "unknown"

        # Se é localhost, permite tudo
        if client_ip in self.LOCALHOST_IPS:
            return await call_next(request)

        # Verifica se é via Cloudflare (header CF-Connecting-IP)
        cf_ip = request.headers.get("CF-Connecting-IP")
        is_via_cloudflare = cf_ip is not None

        if is_via_cloudflare:
            path = request.url.path

            # Verifica se path está permitido
            is_allowed = any(path.startswith(allowed) for allowed in self.ALLOWED_PUBLIC_PATHS)

            if not is_allowed:
                logger.warning(f"🚫 Blocked public access to {path} from {cf_ip}")
                return JSONResponse(
                    status_code=403,
                    content={
                        "error": "Access forbidden",
                        "message": "This endpoint is not publicly accessible. Use localhost or authorized domain.",
                        "path": path
                    }
                )

        # Continua normalmente
        return await call_next(request)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting simples por IP

    Limites:
    - 100 requests por minuto por IP
    - 1000 requests por hora por IP
    """

    def __init__(self, app, requests_per_minute: int = 100, requests_per_hour: int = 1000):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour

        # Armazena timestamps de requests por IP
        self.minute_requests = defaultdict(lambda: deque(maxlen=requests_per_minute))
        self.hour_requests = defaultdict(lambda: deque(maxlen=requests_per_hour))

    async def dispatch(self, request: Request, call_next: Callable):
        # Get client IP (CF-Connecting-IP se via Cloudflare, senão client.host)
        client_ip = request.headers.get("CF-Connecting-IP") or (
            request.client.host if request.client else "unknown"
        )

        # Se é localhost, não aplica rate limit
        if client_ip in ["127.0.0.1", "localhost", "::1"]:
            return await call_next(request)

        now = time.time()

        # Limpa requests antigos
        minute_ago = now - 60
        hour_ago = now - 3600

        minute_reqs = self.minute_requests[client_ip]
        hour_reqs = self.hour_requests[client_ip]

        # Remove requests antigos
        while minute_reqs and minute_reqs[0] < minute_ago:
            minute_reqs.popleft()
        while hour_reqs and hour_reqs[0] < hour_ago:
            hour_reqs.popleft()

        # Verifica limites
        if len(minute_reqs) >= self.requests_per_minute:
            logger.warning(f"⚠️ Rate limit exceeded (minute) for {client_ip}")
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded",
                    "message": f"Maximum {self.requests_per_minute} requests per minute",
                    "retry_after": 60
                }
            )

        if len(hour_reqs) >= self.requests_per_hour:
            logger.warning(f"⚠️ Rate limit exceeded (hour) for {client_ip}")
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded",
                    "message": f"Maximum {self.requests_per_hour} requests per hour",
                    "retry_after": 3600
                }
            )

        # Adiciona request atual
        minute_reqs.append(now)
        hour_reqs.append(now)

        # Continua
        return await call_next(request)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Adiciona headers de segurança"""

    async def dispatch(self, request: Request, call_next: Callable):
        response = await call_next(request)

        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        return response
