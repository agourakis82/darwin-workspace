#!/usr/bin/env python3
"""
Darwin Backend - Cloud Run Simple Starter
Minimal version that only loads core routes
"""
import uvicorn
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Create minimal app
app = FastAPI(title="Darwin Backend - Cloud", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "darwin-backend-cloud",
        "environment": os.getenv("ENVIRONMENT", "unknown")
    }

@app.get("/")
async def root():
    return {"message": "Darwin Backend - Cloud Version"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8091))
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    )
