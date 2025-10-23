#!/usr/bin/env python3
"""
Darwin Backend Server Starter
Runs the backend without event loop conflicts
"""
import uvicorn
import sys
import os
from dotenv import load_dotenv

# Load production environment
load_dotenv('.env.production')

# Add app directory to path
sys.path.insert(0, os.path.dirname(__file__))

# Use cloud-optimized main if ENVIRONMENT=production
if os.getenv("ENVIRONMENT") == "production":
    try:
        from app.main_cloud import app
        print("✅ Using cloud-optimized main")
    except:
        from app.main import app
        print("⚠️  Fallback to full main")
else:
    from app.main import app

if __name__ == "__main__":
    # Get port from environment (Cloud Run provides PORT env var)
    port = int(os.getenv("PORT", 8091))

    # Use appropriate main based on environment
    app_module = "app.main_cloud:app" if os.getenv("ENVIRONMENT") == "production" else "app.main:app"
    print(f"🚀 Starting uvicorn with: {app_module}")

    uvicorn.run(
        app_module,
        host="0.0.0.0",
        port=port,
        reload=False,
        workers=1,
        log_level="info"
    )
