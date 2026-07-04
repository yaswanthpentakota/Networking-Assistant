from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import json

from . import models, schemas, nlp_service
from .database import get_db

router = APIRouter()

@router.post("/generate", response_model=schemas.GenerateResponse)
def generate(request: schemas.GenerateRequest, db: Session = Depends(get_db)):
    # 1. Extract themes
    combined_text = f"{request.event_description} {request.interests}"
    themes = nlp_service.extract_themes(combined_text)
    
    # 2. Generate starters
    starters = nlp_service.generate_starters(request.event_description, request.interests, themes)
    
    # 3. Save to database
    db_history = models.ConversationHistory(
        event_description=request.event_description,
        interests=request.interests,
        themes=json.dumps(themes),
        generated_starters=json.dumps(starters),
        is_useful=False
    )
    db.add(db_history)
    db.commit()
    db.refresh(db_history)
    
    return schemas.GenerateResponse(
        themes=themes,
        starters=starters,
        history_id=db_history.id
    )

@router.get("/factcheck")
def factcheck(query: str):
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    summary = nlp_service.fact_check(query)
    return {"query": query, "summary": summary}

@router.get("/history", response_model=List[schemas.HistoryItem])
def get_history(db: Session = Depends(get_db)):
    history = db.query(models.ConversationHistory).order_by(models.ConversationHistory.id.desc()).all()
    return history

@router.post("/feedback")
def update_feedback(feedback: schemas.FeedbackRequest, db: Session = Depends(get_db)):
    item = db.query(models.ConversationHistory).filter(models.ConversationHistory.id == feedback.history_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="History item not found")
    
    item.is_useful = feedback.is_useful
    db.commit()
    return {"status": "success", "history_id": feedback.history_id, "is_useful": item.is_useful}
