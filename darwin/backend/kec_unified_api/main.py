"""DARWIN Backend - Entry Point

Ponto de entrada único do backend.
Importa o app do main.py unificado em app/main.py
"""

from app.main import app

# Re-export app for uvicorn
__all__ = ["app"]

if __name__ == "__main__":
    import uvicorn
    import os
    
    # Get port from environment
    port = int(os.getenv("PORT", os.getenv("BACKEND_PORT", 8090)))
    
    # Run server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )
