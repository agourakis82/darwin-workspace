"""
Darwin Security System
Multi-layer authentication and authorization
"""

import secrets
import hashlib
from typing import Optional, List
from datetime import datetime, timedelta
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import json
from pathlib import Path

from .logging import get_logger

# Security configuration
SECRETS_FILE = Path("/opt/darwin/secrets/api_tokens.json")
SECRETS_FILE.parent.mkdir(parents=True, exist_ok=True)

security = HTTPBearer()


class APIToken(BaseModel):
    """API Token model"""
    token: str
    name: str
    permissions: List[str]
    created_at: datetime
    expires_at: Optional[datetime] = None
    last_used: Optional[datetime] = None
    request_count: int = 0
    rate_limit_per_hour: int = 1000


class TokenManager:
    """Manage API tokens securely"""

    def __init__(self):
        self.tokens_file = SECRETS_FILE
        self.logger = get_logger("core.security.token_manager")
        self.tokens = self._load_tokens()

    def _load_tokens(self) -> dict:
        """Load tokens from secure storage"""
        if not self.tokens_file.exists():
            # Create default admin token on first run
            admin_token = self._generate_secure_token()
            default_tokens = {
                admin_token: {
                    "token": admin_token,
                    "name": "admin",
                    "permissions": ["*"],  # Full access
                    "created_at": datetime.now().isoformat(),
                    "expires_at": None,
                    "last_used": None,
                    "request_count": 0,
                    "rate_limit_per_hour": 10000
                }
            }
            self._save_tokens(default_tokens)
            self.logger.info(
                "New admin API token generated and stored at %s. Retrieve it securely from this location.",
                self.tokens_file,
            )
            return default_tokens

        with open(self.tokens_file, 'r') as f:
            return json.load(f)

    def _save_tokens(self, tokens: dict):
        """Save tokens securely"""
        with open(self.tokens_file, 'w') as f:
            json.dump(tokens, f, indent=2)
        # Restrict permissions (owner read/write only)
        self.tokens_file.chmod(0o600)

    def _generate_secure_token(self) -> str:
        """Generate cryptographically secure token"""
        # Format: darwin_<64-char-hex>
        random_bytes = secrets.token_bytes(32)
        token_hash = hashlib.sha256(random_bytes).hexdigest()
        return f"darwin_{token_hash}"

    def create_token(
        self,
        name: str,
        permissions: List[str],
        rate_limit: int = 1000,
        expires_days: Optional[int] = None
    ) -> str:
        """Create new API token"""
        token = self._generate_secure_token()

        expires_at = None
        if expires_days:
            expires_at = (datetime.now() + timedelta(days=expires_days)).isoformat()

        self.tokens[token] = {
            "token": token,
            "name": name,
            "permissions": permissions,
            "created_at": datetime.now().isoformat(),
            "expires_at": expires_at,
            "last_used": None,
            "request_count": 0,
            "rate_limit_per_hour": rate_limit
        }

        self._save_tokens(self.tokens)
        return token

    def validate_token(self, token: str) -> Optional[dict]:
        """Validate token and check expiration"""
        if token not in self.tokens:
            return None

        token_data = self.tokens[token]

        # Check expiration
        if token_data["expires_at"]:
            expires = datetime.fromisoformat(token_data["expires_at"])
            if datetime.now() > expires:
                return None

        # Update usage stats
        token_data["last_used"] = datetime.now().isoformat()
        token_data["request_count"] += 1
        self._save_tokens(self.tokens)

        return token_data

    def check_rate_limit(self, token_data: dict) -> bool:
        """Check if token has exceeded rate limit"""
        # Simple hourly rate limit
        # TODO: Implement sliding window rate limiting
        last_used = token_data.get("last_used")
        if not last_used:
            return True

        last_used_dt = datetime.fromisoformat(last_used)
        if datetime.now() - last_used_dt > timedelta(hours=1):
            # Reset counter
            token_data["request_count"] = 0
            return True

        return token_data["request_count"] < token_data["rate_limit_per_hour"]

    def has_permission(self, token_data: dict, required_permission: str) -> bool:
        """Check if token has required permission"""
        permissions = token_data["permissions"]

        # Wildcard permission grants all access
        if "*" in permissions:
            return True

        # Check exact match or prefix match
        for perm in permissions:
            if perm == required_permission:
                return True
            if perm.endswith("*") and required_permission.startswith(perm[:-1]):
                return True

        return False

    def revoke_token(self, token: str):
        """Revoke a token"""
        if token in self.tokens:
            del self.tokens[token]
            self._save_tokens(self.tokens)

    def list_tokens(self) -> List[dict]:
        """List all tokens (without token values)"""
        return [
            {
                "name": data["name"],
                "permissions": data["permissions"],
                "created_at": data["created_at"],
                "expires_at": data["expires_at"],
                "last_used": data["last_used"],
                "request_count": data["request_count"]
            }
            for data in self.tokens.values()
        ]


# Global token manager
token_manager = TokenManager()


async def get_current_token(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> dict:
    """
    Dependency to get and validate current token

    Usage:
        @app.get("/protected")
        async def protected_route(token: dict = Depends(get_current_token)):
            return {"message": f"Hello {token['name']}"}
    """
    token = credentials.credentials

    # Validate token
    token_data = token_manager.validate_token(token)
    if not token_data:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    # Check rate limit
    if not token_manager.check_rate_limit(token_data):
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded"
        )

    return token_data


def require_permission(permission: str):
    """
    Dependency to require specific permission

    Usage:
        @app.get("/admin")
        async def admin_route(token: dict = Depends(require_permission("admin"))):
            return {"message": "Admin access granted"}
    """
    async def permission_checker(
        token_data: dict = Depends(get_current_token)
    ) -> dict:
        if not token_manager.has_permission(token_data, permission):
            raise HTTPException(
                status_code=403,
                detail=f"Permission denied: {permission} required"
            )
        return token_data

    return permission_checker


# Permission levels
class Permissions:
    """Standard permission definitions"""
    ADMIN = "admin"
    READ = "read"
    WRITE = "write"

    # Plugin-specific permissions
    PLUGINS_READ = "plugins:read"
    PLUGINS_WRITE = "plugins:write"
    PLUGINS_ADMIN = "plugins:admin"

    # Meta-discovery permissions (highly valuable!)
    META_DISCOVERY_READ = "meta-discovery:read"
    META_DISCOVERY_GENERATE = "meta-discovery:generate"
    META_DISCOVERY_ADMIN = "meta-discovery:admin"

    # Heliobiology permissions
    HELIOBIOLOGY_READ = "heliobiology:read"
    HELIOBIOLOGY_CORRELATE = "heliobiology:correlate"

    # Research data permissions
    RESEARCH_READ = "research:read"
    RESEARCH_WRITE = "research:write"
    RESEARCH_DELETE = "research:delete"
