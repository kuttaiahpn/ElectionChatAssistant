"""Pydantic models for request/response validation."""
from typing import Optional, List
from pydantic import BaseModel

class ChatRequest(BaseModel):
    """Incoming chat request from frontend."""
    message: str          # User's message text
    session_id: str       # Conversation session ID
    # user_id comes from Firebase Auth context

class ChatResponse(BaseModel):
    """Response returned to frontend."""
    reply: str                              # Agent's text response
    milestones_updated: Optional[List[str]] = None    # IDs of any milestones updated
    session_id: str

class MilestoneUpdate(BaseModel):
    """Schema for updating a voter milestone."""
    milestone_id: str
    status: str
