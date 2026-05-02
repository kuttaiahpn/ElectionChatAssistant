"""Generator for FAQs data."""
import json
import logging
from typing import Any
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

async def generate_faqs(client: genai.Client) -> list[dict[str, Any]]:
    """Generate realistic FAQs for Karnataka state election using Gemini.
    
    Args:
        client: The initialized Gemini client.
        
    Returns:
        A list of dictionaries representing FAQs.
    """
    logger.info("Generating FAQs...")
    
    prompt = """Generate 30 realistic FAQ entries for a Karnataka State Legislative Assembly Election in India.
    Topics should include: registration, voting_process, documents, results, general.
    Include some generic national-level FAQs (region: "national") and some Karnataka-specific ones (region: "KA").
    Questions should be realistic things a first-time or returning voter in Karnataka would actually ask.
    Tag with applicable personas: ["first_time_voter", "returning_voter", "election_worker", "overseas_voter"].
    Vary priority (1-100, where higher is more commonly asked).
    Return as a JSON array matching the following schema:

    Schema per object:
    {
      "faq_id": "string",
      "question": "string",
      "answer": "string (markdown-formatted)",
      "topic": "registration | voting_process | documents | results | general",
      "applicable_personas": ["string"],
      "tags": ["string"],
      "priority": number,
      "region": "national | KA",
      "language": "en"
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
    logger.info(f"Generated {len(data)} FAQs.")
    return data
