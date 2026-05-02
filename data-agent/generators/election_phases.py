"""Generator for election phases data."""
import json
import logging
from typing import Any
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

async def generate_election_phases(client: genai.Client) -> list[dict[str, Any]]:
    """Generate realistic Karnataka state election phase data using Gemini.
    
    Args:
        client: The initialized Gemini client.
        
    Returns:
        A list of dictionaries representing election phases.
    """
    logger.info("Generating election phases...")
    
    prompt = """Generate 8 realistic election phases for a Karnataka State Legislative Assembly Election in India.
    Return as a JSON array matching the following schema. Ensure all dates are realistic.
    Include phases like: notification, nomination, scrutiny, campaigning, polling, counting, results.
    Mix statuses between "completed", "active", and "upcoming".
    Region should be "KA" (Karnataka).

    Schema per object:
    {
      "phase_id": "string",
      "title": "string",
      "description": "string",
      "start_date": "ISO8601 timestamp string",
      "end_date": "ISO8601 timestamp string",
      "region": "KA",
      "election_type": "state",
      "status": "upcoming | active | completed",
      "key_deadlines": [
        {
          "label": "string",
          "date": "ISO8601 timestamp string",
          "description": "string"
        }
      ],
      "order": number
    }
    """
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        ),
    )
    
    data = json.loads(response.text)
    logger.info(f"Generated {len(data)} election phases.")
    return data
