import json

import pytest
from starlette.requests import Request

from app.core.exceptions import (
    APIError,
    DomainError,
    MCPError,
    api_error_handler,
    general_exception_handler,
    validation_error_handler,
)

pytestmark = pytest.mark.unit


def _make_request() -> Request:
    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    return Request({"type": "http", "method": "GET", "path": "/", "headers": []}, receive)


def test_domain_error_sets_prefixed_code():
    error = DomainError("domain failure", "kec")
    assert error.code == "DOMAIN_ERROR_KEC"
    assert isinstance(error, APIError)


def test_mcp_error_uses_mcp_code():
    error = MCPError("mcp failed")
    assert error.code == "MCP_ERROR"


@pytest.mark.asyncio
async def test_api_error_handler_serializes_api_error():
    request = _make_request()
    error = APIError("boom", code="CUSTOM")

    response = await api_error_handler(request, error)
    payload = json.loads(response.body)

    assert response.status_code == 500
    assert payload == {
        "error": True,
        "message": "boom",
        "code": "CUSTOM",
        "type": "api_error",
    }


@pytest.mark.asyncio
async def test_general_exception_handler_masks_exception_message():
    request = _make_request()
    response = await general_exception_handler(request, RuntimeError("unexpected"))
    payload = json.loads(response.body)

    assert response.status_code == 500
    assert payload == {
        "error": True,
        "message": "Internal server error",
        "type": "general_error",
    }


@pytest.mark.asyncio
async def test_validation_error_handler_sets_unprocessable_status():
    request = _make_request()
    response = await validation_error_handler(request, ValueError("invalid"))
    payload = json.loads(response.body)

    assert response.status_code == 422
    assert payload == {
        "error": True,
        "message": "Validation error",
        "type": "validation_error",
    }
