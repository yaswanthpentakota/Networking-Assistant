from pydantic import BaseModel
from typing import List, Optional

class GenerateRequest(BaseModel):
    event_description: str
    interests: str

class GenerateResponse(BaseModel):
    themes: List[str]
    starters: List[str]
    history_id: int

class HistoryItem(BaseModel):
    id: int
    event_description: str
    interests: str
    themes: str
    generated_starters: str
    is_useful: bool

    class Config:
        orm_mode = True
        from_attributes = True

class FeedbackRequest(BaseModel):
    history_id: int
    is_useful: bool
