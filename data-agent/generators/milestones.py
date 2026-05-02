"""Generator for milestone templates data."""
import json
import logging
from typing import Any
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

async def generate_milestones(client: genai.Client) -> list[dict[str, Any]]:
    """Generate milestone templates for each persona using Gemini.
    
    Args:
        client: The initialized Gemini client.
        
    Returns:
        A list of dictionaries representing milestone templates.
    """
    logger.info("Generating milestone templates...")
    
    prompt = """Generate 8 milestone templates for the "first_time_voter" persona, and 8 for "returning_voter".
    The canonical milestone IDs MUST be: 
    voter_registration, voter_id_card, know_your_constituency, polling_station_locator, documents_preparation, polling_day_prep, cast_your_vote, post_voting.
    
    Customize tips and documents_needed per persona.
    All start with status "not_started".
    Order should go from 1 to 8.
    
    Return as a JSON array where each object has a 'persona' field alongside the milestone data.
    Schema per object:
    {
      "persona": "first_time_voter | returning_voter | election_worker | overseas_voter",
      "milestone_id": "string",
      "title": "string",
      "description": "string",
      "order": number,
      "status": "not_started",
      "icon": "string (Material icon name like 'how_to_reg' or 'how_to_vote')",
      "tips": ["string"],
      "documents_needed": ["string"]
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
    logger.info(f"Generated {len(data)} milestone templates.")
    return data
