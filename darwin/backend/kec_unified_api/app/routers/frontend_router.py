"""Frontend Router - Serve Web Chat Interface

🎨 FRONTEND WEB INTERFACE
FastAPI router to serve the DARWIN AI Chat web interface.

Endpoints:
- GET / - Redirect to chat interface
- GET /chat - Serve chat.html
- GET /static/{file} - Serve static files
"""

from fastapi import APIRouter, Response
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from pathlib import Path
import logging

from ..core.logging import get_logger

logger = get_logger("darwin.frontend")

router = APIRouter(tags=["Frontend"])

# Get static files directory
STATIC_DIR = Path(__file__).parent.parent / "static"


@router.get("/", response_class=RedirectResponse)
async def root():
    """
    🏠 ROOT - Redirect to Chat Interface

    Redirects to the main chat interface.
    """
    return RedirectResponse(url="/chat")


@router.get("/chat", response_class=HTMLResponse)
async def chat_interface():
    """
    💬 CHAT INTERFACE

    Serve the DARWIN AI Chat web interface.
    Beautiful, modern chat UI for interacting with specialized local models.

    Features:
    - Model/domain selection
    - Real-time chat
    - Message history
    - Responsive design
    - 100% client-side (no server-side rendering)
    """
    try:
        chat_file = STATIC_DIR / "chat.html"

        if not chat_file.exists():
            logger.error(f"Chat HTML file not found: {chat_file}")
            return HTMLResponse(
                content="""
                <html>
                    <body>
                        <h1>Error: Chat interface not found</h1>
                        <p>The chat.html file is missing. Please check your installation.</p>
                    </body>
                </html>
                """,
                status_code=404
            )

        # Read and serve the HTML file
        with open(chat_file, 'r', encoding='utf-8') as f:
            html_content = f.read()

        logger.info("Serving chat interface")
        return HTMLResponse(content=html_content)

    except Exception as e:
        logger.error(f"Error serving chat interface: {e}")
        return HTMLResponse(
            content=f"""
            <html>
                <body>
                    <h1>Error loading chat interface</h1>
                    <p>{str(e)}</p>
                </body>
            </html>
            """,
            status_code=500
        )


@router.get("/static/{file_path:path}")
async def serve_static(file_path: str):
    """
    📁 STATIC FILES

    Serve static files (CSS, JS, images, etc.)
    """
    try:
        file = STATIC_DIR / file_path

        if not file.exists() or not file.is_file():
            logger.warning(f"Static file not found: {file_path}")
            return Response(content="File not found", status_code=404)

        # Security: prevent directory traversal
        if not str(file.resolve()).startswith(str(STATIC_DIR.resolve())):
            logger.warning(f"Attempted directory traversal: {file_path}")
            return Response(content="Forbidden", status_code=403)

        return FileResponse(file)

    except Exception as e:
        logger.error(f"Error serving static file {file_path}: {e}")
        return Response(content="Internal server error", status_code=500)


@router.get("/health/frontend")
async def frontend_health():
    """
    🏥 FRONTEND HEALTH CHECK

    Check if frontend files are accessible.
    """
    try:
        chat_file = STATIC_DIR / "chat.html"

        return {
            "status": "healthy" if chat_file.exists() else "degraded",
            "chat_interface_available": chat_file.exists(),
            "static_dir": str(STATIC_DIR),
            "static_dir_exists": STATIC_DIR.exists()
        }

    except Exception as e:
        logger.error(f"Frontend health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


# ==================== EXPORTS ====================

__all__ = ["router"]
