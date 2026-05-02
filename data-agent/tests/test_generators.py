"""Unit tests for data generators."""
import json
import pytest
from unittest.mock import MagicMock, AsyncMock

from generators.election_phases import generate_election_phases
from generators.faqs import generate_faqs

@pytest.fixture
def mock_gemini_client():
    client = MagicMock()
    # We'll set the return value of generate_content per test
    return client

@pytest.mark.asyncio
async def test_generate_election_phases(mock_gemini_client):
    # Arrange
    dummy_response_data = [
        {
            "phase_id": "test_phase",
            "title": "Test Phase",
            "description": "A test phase",
            "start_date": "2024-04-01T00:00:00Z",
            "end_date": "2024-04-10T00:00:00Z",
            "region": "KA",
            "election_type": "state",
            "status": "upcoming",
            "key_deadlines": [],
            "order": 1
        }
    ]
    
    mock_response = MagicMock()
    mock_response.text = json.dumps(dummy_response_data)
    mock_gemini_client.models.generate_content.return_value = mock_response

    # Act
    result = await generate_election_phases(mock_gemini_client)

    # Assert
    assert len(result) == 1
    assert result[0]["phase_id"] == "test_phase"
    assert result[0]["region"] == "KA"
    mock_gemini_client.models.generate_content.assert_called_once()

@pytest.mark.asyncio
async def test_generate_faqs(mock_gemini_client):
    # Arrange
    dummy_response_data = [
        {
            "faq_id": "faq_1",
            "question": "How to register?",
            "answer": "Go to the portal.",
            "topic": "registration",
            "applicable_personas": ["first_time_voter"],
            "tags": ["registration"],
            "priority": 100,
            "region": "KA",
            "language": "en"
        }
    ]
    
    mock_response = MagicMock()
    mock_response.text = json.dumps(dummy_response_data)
    mock_gemini_client.models.generate_content.return_value = mock_response

    # Act
    result = await generate_faqs(mock_gemini_client)

    # Assert
    assert len(result) == 1
    assert result[0]["faq_id"] == "faq_1"
    assert "first_time_voter" in result[0]["applicable_personas"]
