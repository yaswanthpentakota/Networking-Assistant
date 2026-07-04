from sqlalchemy import Column, Integer, String, Boolean
from .database import Base

class ConversationHistory(Base):
    __tablename__ = "conversation_history"

    id = Column(Integer, primary_key=True, index=True)
    event_description = Column(String, index=True)
    interests = Column(String)
    themes = Column(String)
    generated_starters = Column(String)
    is_useful = Column(Boolean, default=False)
