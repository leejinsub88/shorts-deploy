#!/usr/bin/env python3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Scoring Service", version="1.0.0")

class ScoreRequest(BaseModel):
    topic_title: str
    topic_summary: str
    tier1_count: int
    virality_score: float
    narrative_score: float
    source_count: int

class ScoreResponse(BaseModel):
    final_score: float
    must_produce: bool
    production_type: str

@app.get("/")
def root():
    return {"service": "Scoring Service", "version": "1.0.0", "status": "healthy"}

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/calculate_score", response_model=ScoreResponse)
def calculate_score(req: ScoreRequest):
    base_score = req.virality_score * 0.5 + req.narrative_score * 0.3
    tier1_bonus = min(req.tier1_count * 10, 50)
    
    source_boost = 0.0
    if req.source_count >= 3 and req.virality_score >= 70:
        source_boost = min(0.4, 0.2 * (req.source_count / 3))
    
    multiplier = 1.0 + source_boost
    final_score = (base_score + tier1_bonus) * multiplier
    must_produce = req.virality_score >= 70 or final_score >= 60
    production_type = "image_shortform"
    
    logger.info(f"✅ Score: {final_score:.2f}, Must: {must_produce}")
    
    return ScoreResponse(
        final_score=round(final_score, 2),
        must_produce=must_produce,
        production_type=production_type
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=False)
