"""Tests for Pydantic models."""
import pytest
from functions.models import ChatRequest, ChatResponse, MilestoneUpdate

def test_chat_request_valid():
    """Test ChatRequest model validation."""
    data = {
        "message": "Hello",
        "session_id": "session123"
    }
    req = ChatRequest(**data)
    assert req.message == "Hello"
    assert req.session_id == "session123"

def test_chat_response_valid():
    """Test ChatResponse model validation."""
    data = {
        "reply": "Hi there!",
        "milestones_updated": ["voter_registration"],
        "session_id": "session123"
    }
    res = ChatResponse(**data)
    assert res.reply == "Hi there!"
    assert res.milestones_updated == ["voter_registration"]
    assert res.session_id == "session123"

def test_chat_response_optional_milestones():
    """Test ChatResponse model validation with no milestones."""
    data = {
        "reply": "Hi there!",
        "session_id": "session123"
    }
    res = ChatResponse(**data)
    assert res.reply == "Hi there!"
    assert res.milestones_updated is None
    assert res.session_id == "session123"

def test_milestone_update_valid():
    """Test MilestoneUpdate model validation."""
    data = {
        "milestone_id": "voter_registration",
        "status": "completed"
    }
    update = MilestoneUpdate(**data)
    assert update.milestone_id == "voter_registration"
    assert update.status == "completed"
