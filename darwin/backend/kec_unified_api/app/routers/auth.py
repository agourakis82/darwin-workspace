from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional, List
import os
import secrets
import hashlib

from ..core.logging import get_logger

router = APIRouter(prefix="/auth", tags=["authentication"])

auth_logger = get_logger("routers.auth")

# Security settings
SECRET_KEY = os.getenv("AUTH_SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

if SECRET_KEY == "your-secret-key-change-in-production":
    auth_logger.warning(
        "AUTH_SECRET_KEY is using the default development value. Set AUTH_SECRET_KEY in the environment for production."
    )


def _get_auth_env(var_name: str, default: str) -> str:
    value = os.getenv(var_name)
    if value:
        return value
    auth_logger.warning(
        "Environment variable %s not set; falling back to development default.", var_name
    )
    return default


# Hardcoded user for personal login - in production, use DB
USERNAME = _get_auth_env("AUTH_USERNAME", "admin")
PASSWORD = _get_auth_env("AUTH_PASSWORD", "admin")

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class APITokenCreate(BaseModel):
    name: str = Field(..., description="Descriptive name for this API token")
    description: Optional[str] = Field(None, description="Optional description")
    expires_in_days: Optional[int] = Field(None, description="Token expiration in days (null = never expires)")

class APITokenResponse(BaseModel):
    token_id: str
    name: str
    description: Optional[str]
    token: str  # Only shown once during creation
    created_at: str
    expires_at: Optional[str]
    last_used: Optional[str]

class APITokenInfo(BaseModel):
    token_id: str
    name: str
    description: Optional[str]
    created_at: str
    expires_at: Optional[str]
    last_used: Optional[str]
    is_active: bool

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    if request.username != USERNAME:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Simple password comparison for local development
    if request.password != PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": USERNAME}, expires_delta=access_token_expires
    )
    
    return TokenResponse(access_token=access_token)

# Optional: logout endpoint (invalidate token client-side)
@router.post("/logout")
async def logout():
    return {"message": "Logged out successfully - clear token client-side"}

# In-memory storage for API tokens (in production, use database)
API_TOKENS = {}  # {token_hash: {token_id, name, description, created_at, expires_at, last_used}}

# Pre-register known tokens from environment variables
def init_tokens():
    """Initialize tokens from environment and secure storage"""
    # MCP Token
    mcp_token = os.getenv("MCP_TOKEN")
    if mcp_token:
        mcp_hash = hashlib.sha256(mcp_token.encode()).hexdigest()
        API_TOKENS[mcp_hash] = {
            "token_id": "token_mcp_permanent",
            "name": "MCP Server Token",
            "description": "Permanent token for Claude MCP integration",
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": None,
            "last_used": None,
            "permissions": ["*"]
        }
        auth_logger.info("MCP_TOKEN loaded from environment")
    else:
        auth_logger.info("MCP_TOKEN not set; skipping MCP integration token preload")

    admin_token = os.getenv("ADMIN_TOKEN")
    if admin_token:
        admin_hash = hashlib.sha256(admin_token.encode()).hexdigest()
        API_TOKENS[admin_hash] = {
            "token_id": "token_admin",
            "name": "Admin Token",
            "description": "Full system access",
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": None,
            "last_used": None,
            "permissions": ["*"]
        }
        auth_logger.info("ADMIN_TOKEN loaded from environment")
    else:
        auth_logger.info("ADMIN_TOKEN not set; no static admin API token registered")

init_tokens()

def generate_api_token():
    """Generate a secure random API token"""
    return f"darwin_{secrets.token_urlsafe(32)}"

def hash_token(token: str) -> str:
    """Hash token for secure storage"""
    return hashlib.sha256(token.encode()).hexdigest()

# Dependency for protected routes
security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token or API token"""
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token = credentials.credentials

    # Check if it's an API token (starts with darwin_)
    if token.startswith("darwin_"):
        token_hash = hash_token(token)
        token_data = API_TOKENS.get(token_hash)

        if not token_data:
            raise credentials_exception

        # Check if token is expired
        if token_data.get("expires_at"):
            expires_at = datetime.fromisoformat(token_data["expires_at"])
            if datetime.utcnow() > expires_at:
                raise HTTPException(status_code=401, detail="Token expired")

        # Update last used timestamp
        token_data["last_used"] = datetime.utcnow().isoformat()

        return USERNAME  # API tokens belong to the main user

    # Otherwise, validate as JWT token
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    return username

@router.post("/tokens", response_model=APITokenResponse)
async def create_api_token(
    request: APITokenCreate,
    username: str = Depends(get_current_user)
):
    """Create a new API token"""
    token = generate_api_token()
    token_hash = hash_token(token)
    token_id = f"token_{secrets.token_hex(8)}"

    created_at = datetime.utcnow()
    expires_at = None
    if request.expires_in_days:
        expires_at = created_at + timedelta(days=request.expires_in_days)

    token_data = {
        "token_id": token_id,
        "name": request.name,
        "description": request.description,
        "created_at": created_at.isoformat(),
        "expires_at": expires_at.isoformat() if expires_at else None,
        "last_used": None
    }

    API_TOKENS[token_hash] = token_data

    return APITokenResponse(
        token=token,  # Only shown once!
        **token_data
    )

@router.get("/tokens", response_model=List[APITokenInfo])
async def list_api_tokens(username: str = Depends(get_current_user)):
    """List all API tokens (without revealing the actual token)"""
    tokens = []
    for token_hash, token_data in API_TOKENS.items():
        is_active = True
        if token_data.get("expires_at"):
            expires_at = datetime.fromisoformat(token_data["expires_at"])
            is_active = datetime.utcnow() <= expires_at

        tokens.append(APITokenInfo(**token_data, is_active=is_active))

    return tokens

@router.delete("/tokens/{token_id}")
async def revoke_api_token(token_id: str, username: str = Depends(get_current_user)):
    """Revoke (delete) an API token"""
    for token_hash, token_data in list(API_TOKENS.items()):
        if token_data["token_id"] == token_id:
            del API_TOKENS[token_hash]
            return {"message": f"Token {token_id} revoked successfully"}

    raise HTTPException(status_code=404, detail="Token not found")
