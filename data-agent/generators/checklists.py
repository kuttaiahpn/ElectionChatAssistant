"""Generator for document checklists data."""
import json
import logging
from typing import Any
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

async def generate_checklists(client: genai.Client) -> list[dict[str, Any]]:
    """Generate realistic document checklists for Karnataka using Gemini.
    
    Args:
        client: The initialized Gemini client.
        
    Returns:
        A list of dictionaries representing document checklists.
    """
    logger.info("Generating document checklists...")
    
    prompt = """Generate document checklists for elections. 
    Create 4 persona-specific checklists for Karnataka ("KA") state and 2 for "national".
    Personas: first_time_voter, returning_voter, election_worker, overseas_voter.
    Include realistic Indian identity documents (Aadhaar, PAN, Voter ID/EPIC, etc.).
    Include alternatives and how_to_obtain instructions specific to Karnataka where applicable.
    
    Return as a JSON array matching the following schema:

    Schema per object:
    {
      "checklist_id": "string",
      "persona": "first_time_voter | returning_voter | election_worker | overseas_voter",
      "state": "KA | national",
      "title": "string",
      "documents": [
        {
          "name": "string",
          "description": "string",
          "mandatory": boolean,
          "alternatives": ["string"],
          "how_to_obtain": "string"
        }
      ]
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
    logger.info(f"Generated {len(data)} document checklists.")
    return data
