"""Generator for knowledge base metadata and dummy documents."""
import json
import logging
from typing import Any
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

async def generate_knowledge_base(client: genai.Client) -> list[dict[str, Any]]:
    """Generate realistic knowledge base metadata entries using Gemini.
    
    Args:
        client: The initialized Gemini client.
        
    Returns:
        A list of dictionaries representing knowledge base entries.
    """
    logger.info("Generating knowledge base metadata...")
    
    prompt = """Generate 10 realistic knowledge base metadata entries for election reference documents.
    Include things like voter guides, ECI handbooks, form instructions.
    Categories: guide, law, process, form.
    Generate realistic content_summary strings for these fictional documents.
    GCS URIs should follow the format: gs://{bucket_placeholder}/knowledge/{category}/document_name.md
    
    Return as a JSON array matching the following schema:
    {
      "doc_id": "string",
      "title": "string",
      "category": "guide | law | process | form",
      "gcs_uri": "string",
      "content_summary": "string",
      "tags": ["string"],
      "applicable_personas": ["string"],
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
    logger.info(f"Generated {len(data)} knowledge base metadata entries.")
    return data
