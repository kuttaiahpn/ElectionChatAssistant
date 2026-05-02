"""Generator for sample users data."""
import json
import logging
from typing import Any
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

async def generate_sample_users(client: genai.Client) -> list[dict[str, Any]]:
    """Generate realistic sample user profiles using Gemini.
    
    Args:
        client: The initialized Gemini client.
        
    Returns:
        A list of dictionaries representing user profiles.
    """
    logger.info("Generating sample users...")
    
    prompt = """Generate 5 realistic sample user profiles for an election app demo in India.
    Include one profile per persona (first_time_voter, returning_voter, election_worker, overseas_voter), plus one extra.
    Use realistic Kannada/Karnataka names.
    All should be in state "KA", but across different districts (e.g., Bengaluru Urban, Mysuru, Mangaluru, Dharwad, Hubli).
    Vary age groups: "18-25", "26-35", "36-50", "51+".
    Language preferences can vary: "en", "kn", "hi".
    
    Return as a JSON array matching the following schema:
    {
      "uid": "string (generate a realistic alphanumeric string 28 chars long)",
      "display_name": "string",
      "persona": "first_time_voter | returning_voter | election_worker | overseas_voter",
      "state": "KA",
      "district": "string",
      "language_pref": "en | hi | ta | te | kn | mr",
      "age_group": "18-25 | 26-35 | 36-50 | 51+",
      "has_voter_id": boolean,
      "onboarding_complete": boolean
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
    logger.info(f"Generated {len(data)} sample users.")
    return data
