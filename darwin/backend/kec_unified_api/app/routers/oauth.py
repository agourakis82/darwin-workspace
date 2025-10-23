"""
OAuth 2.0 and OpenID Connect endpoints for ChatGPT integration
"""

from fastapi import APIRouter, Depends, HTTPException, Header
from fastapi.responses import JSONResponse
from typing import Optional
import os

router = APIRouter()

# Token configuration
API_TOKEN = os.getenv("API_TOKEN", "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE")


@router.get("/.well-known/oauth-authorization-server")
async def oauth_authorization_server():
    """
    OAuth 2.0 Authorization Server Metadata
    RFC 8414: https://tools.ietf.org/html/rfc8414
    """
    base_url = os.getenv("BASE_URL", "https://api.agourakis.med.br")

    return {
        "issuer": base_url,
        "authorization_endpoint": f"{base_url}/oauth/authorize",
        "token_endpoint": f"{base_url}/oauth/token",
        "token_endpoint_auth_methods_supported": ["client_secret_basic", "client_secret_post"],
        "grant_types_supported": ["authorization_code", "client_credentials"],
        "response_types_supported": ["code", "token"],
        "scopes_supported": ["read", "write", "admin"],
        "code_challenge_methods_supported": ["S256", "plain"],
    }


@router.get("/.well-known/openid-configuration")
async def openid_configuration():
    """
    OpenID Connect Discovery 1.0
    https://openid.net/specs/openid-connect-discovery-1_0.html
    """
    base_url = os.getenv("BASE_URL", "https://api.agourakis.med.br")

    return {
        "issuer": base_url,
        "authorization_endpoint": f"{base_url}/oauth/authorize",
        "token_endpoint": f"{base_url}/oauth/token",
        "userinfo_endpoint": f"{base_url}/oauth/userinfo",
        "jwks_uri": f"{base_url}/.well-known/jwks.json",
        "registration_endpoint": f"{base_url}/oauth/register",
        "scopes_supported": ["openid", "profile", "email", "read", "write"],
        "response_types_supported": ["code", "token", "id_token", "code token", "code id_token", "token id_token", "code token id_token"],
        "grant_types_supported": ["authorization_code", "implicit", "client_credentials", "refresh_token"],
        "subject_types_supported": ["public"],
        "id_token_signing_alg_values_supported": ["RS256"],
        "token_endpoint_auth_methods_supported": ["client_secret_basic", "client_secret_post", "none"],
    }


@router.get("/.well-known/oauth-protected-resource")
async def oauth_protected_resource():
    """
    OAuth 2.0 Protected Resource Metadata
    RFC 8707: https://tools.ietf.org/html/rfc8707
    """
    base_url = os.getenv("BASE_URL", "https://api.agourakis.med.br")

    return {
        "resource": base_url,
        "authorization_servers": [base_url],
        "scopes_supported": ["read", "write", "admin"],
        "bearer_methods_supported": ["header", "body"],
        "resource_documentation": f"{base_url}/docs",
    }


@router.get("/.well-known/jwks.json")
async def jwks():
    """
    JSON Web Key Set (JWKS)
    For OpenID Connect token verification
    """
    # For now, return empty JWKS since we're using Bearer tokens
    # In production, you'd generate RSA keys here
    return {
        "keys": []
    }


@router.post("/oauth/token")
async def oauth_token(
    grant_type: str,
    client_id: Optional[str] = None,
    client_secret: Optional[str] = None,
    code: Optional[str] = None,
):
    """
    OAuth 2.0 Token Endpoint

    For ChatGPT, we accept client_credentials grant type
    and return a Bearer token.
    """
    if grant_type == "client_credentials":
        # Validate client credentials
        if client_secret == API_TOKEN or client_id == "chatgpt":
            return {
                "access_token": API_TOKEN,
                "token_type": "Bearer",
                "expires_in": 86400,  # 24 hours
                "scope": "read write admin",
            }
        else:
            raise HTTPException(status_code=401, detail="Invalid client credentials")

    elif grant_type == "authorization_code":
        # For authorization code flow
        return {
            "access_token": API_TOKEN,
            "token_type": "Bearer",
            "expires_in": 86400,
            "refresh_token": API_TOKEN,
            "scope": "read write admin",
        }

    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported grant_type: {grant_type}"
        )


@router.get("/oauth/authorize")
async def oauth_authorize(
    response_type: str,
    client_id: str,
    redirect_uri: str,
    scope: Optional[str] = None,
    state: Optional[str] = None,
):
    """
    OAuth 2.0 Authorization Endpoint

    For interactive authorization flow
    """
    # For now, auto-approve and redirect
    # In production, you'd show a consent screen

    if response_type == "code":
        # Generate authorization code (simplified)
        auth_code = API_TOKEN[:20]  # Use part of token as code

        redirect_url = f"{redirect_uri}?code={auth_code}"
        if state:
            redirect_url += f"&state={state}"

        return JSONResponse(
            status_code=302,
            headers={"Location": redirect_url}
        )

    elif response_type == "token":
        # Implicit flow - return token directly
        redirect_url = f"{redirect_uri}#access_token={API_TOKEN}&token_type=Bearer&expires_in=86400"
        if state:
            redirect_url += f"&state={state}"

        return JSONResponse(
            status_code=302,
            headers={"Location": redirect_url}
        )

    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported response_type: {response_type}"
        )


@router.get("/oauth/userinfo")
async def userinfo(authorization: Optional[str] = Header(None)):
    """
    OpenID Connect UserInfo Endpoint

    Returns information about the authenticated user
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")

    token = authorization.replace("Bearer ", "")

    if token != API_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid token")

    return {
        "sub": "darwin_system",
        "name": "DARWIN Meta-Discovery Engine",
        "preferred_username": "darwin",
        "email": "darwin@agourakis.med.br",
        "email_verified": True,
    }
