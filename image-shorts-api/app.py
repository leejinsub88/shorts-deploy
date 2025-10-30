#!/usr/bin/env python3
import os
import sys
import logging
from contextlib import asynccontextmanager
from typing import Optional, List
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings

logging.basicConfig(
    level=logging.INFO,
    format='{"time":"%(asctime)s", "level":"%(levelname)s", "message":"%(message)s"}'
)
logger = logging.getLogger(__name__)

class Settings(BaseSettings):
    api_key: str = Field(..., alias="API_KEY")
    creatomate_api_key: str = Field(..., alias="CREATOMATE_API_KEY")
    webhook_shared_secret: str = Field(..., alias="WEBHOOK_SHARED_SECRET")
    port: int = Field(8001, alias="PORT")
    
    class Config:
        env_file = ".env"

try:
    settings = Settings()
except Exception as e:
    print(f"❌ Failed to load settings: {e}")
    sys.exit(1)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Starting Image Shorts Render API")
    yield
    logger.info("👋 Shutting down...")

app = FastAPI(title="Image Shorts API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

class RenderRequest(BaseModel):
    images: List[str] = Field(..., min_items=20, max_items=30)
    captions: Optional[List[str]] = None
    main_title: str
    sub_title: str
    channel_name: str

@app.get("/")
def root():
    return {"service": "Image Shorts API", "version": "1.0.0", "status": "healthy"}

@app.get("/health")
def health():
    return {"ok": True, "port": settings.port}

@app.post("/render_short")
def render_short(request: RenderRequest, x_api_key: str = Header(...)):
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    logger.info(f"📥 Render request: {len(request.images)} images")
    
    render_id = f"test_render_{int(datetime.now().timestamp())}"
    
    return {
        "ok": True,
        "render_id": render_id,
        "status": "queued"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=settings.port, reload=False)
