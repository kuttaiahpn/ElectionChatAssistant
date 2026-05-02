"""Tests for the ElectionAgent logic."""
import pytest
from unittest.mock import MagicMock, patch
from functions.config import Config
from functions.agent import ElectionAgent

@pytest.fixture
def mock_agent():
    with patch('functions.agent.genai.Client') as MockClient:
        config = Config(gcp_project_id="test", gcp_location="test", gemini_model="test-model")
        agent = ElectionAgent(config)
        agent.client = MockClient()
        return agent

def test_build_system_prompt_default(mock_agent):
    """Test building default system prompt."""
    profile = {"persona": "first_time_voter", "state": "Karnataka"}
    milestones = [{"id": "registration", "status": "not_started"}]
    prompt = mock_agent._build_system_prompt(profile, milestones)
    assert "Karnataka" in prompt
    assert "first_time_voter" in prompt
    assert "registration: not_started" in prompt
    assert "Be extra patient and explanatory" in prompt # From persona additions

def test_build_system_prompt_no_milestones(mock_agent):
    """Test building default system prompt with no milestones."""
    profile = {"persona": "returning_voter", "state": "Karnataka"}
    prompt = mock_agent._build_system_prompt(profile, [])
    assert "Karnataka" in prompt
    assert "returning_voter" in prompt
    assert "No milestones tracked yet" in prompt

@pytest.mark.asyncio
async def test_chat_text_response(mock_agent):
    """Test agent chat when it returns text."""
    # Mock response with text, no function calls
    mock_response = MagicMock()
    mock_response.text = "Hello there!"
    mock_response.function_calls = None
    mock_agent.client.models.generate_content.return_value = mock_response

    response = await mock_agent.chat(
        "Hi",
        {"persona": "returning_voter"},
        [],
        [],
        "session123"
    )

    assert response.reply == "Hello there!"
    assert response.session_id == "session123"
    assert response.milestones_updated is None

@pytest.mark.asyncio
async def test_chat_function_call(mock_agent):
    """Test agent chat when it returns a function call."""
    # First response: function call
    mock_func_call = MagicMock()
    mock_func_call.name = "get_timeline_status"
    mock_func_call.args = {"user_id": "user123"}
    
    mock_response_1 = MagicMock()
    mock_response_1.function_calls = [mock_func_call]
    mock_response_1.candidates = [MagicMock()] # For content
    
    # Second response: text
    mock_response_2 = MagicMock()
    mock_response_2.function_calls = None
    mock_response_2.text = "You are doing great!"
    
    mock_agent.client.models.generate_content.side_effect = [mock_response_1, mock_response_2]

    response = await mock_agent.chat(
        "What is my status?",
        {"persona": "returning_voter", "uid": "user123"},
        [],
        [],
        "session123"
    )

    assert response.reply == "You are doing great!"
    assert response.session_id == "session123"
    assert mock_agent.client.models.generate_content.call_count == 2
