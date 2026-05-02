"""Main orchestrator script to generate data and optionally seed databases."""
import asyncio
import json
import logging
import os
from pathlib import Path
from google import genai
from config import config

from generators.election_phases import generate_election_phases
from generators.faqs import generate_faqs
from generators.checklists import generate_checklists
from generators.milestones import generate_milestones
from generators.knowledge_base import generate_knowledge_base
from generators.sample_users import generate_sample_users

from seed_firestore import seed_firestore
from upload_to_gcs import upload_to_gcs

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

async def main():
    logger.info("Initializing Data Agent...")
    
    # Initialize Gemini client
    client = genai.Client(vertexai=True, project=config.gcp_project_id, location=config.gcp_location)
    
    # Ensure generated directory exists
    output_dir = Path("generated")
    output_dir.mkdir(exist_ok=True)
    
    # We will run generators sequentially to avoid rate limits on Vertex AI
    generators = [
        ("election_phases.json", generate_election_phases),
        ("faqs.json", generate_faqs),
        ("checklists.json", generate_checklists),
        ("milestones.json", generate_milestones),
        ("knowledge_base.json", generate_knowledge_base),
        ("sample_users.json", generate_sample_users),
    ]
    
    for filename, generator_func in generators:
        try:
            logger.info(f"Running {generator_func.__name__}...")
            data = await generator_func(client)
            
            output_path = output_dir / filename
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved {filename}")
        except Exception as e:
            logger.error(f"Error generating {filename}: {e}")

    logger.info("Data generation complete.")
    
    logger.info("Automatically seeding Firestore...")
    try:
        seed_firestore()
    except Exception as e:
        logger.error(f"Error seeding Firestore: {e}")
        
    logger.info("Automatically uploading to GCS...")
    try:
        upload_to_gcs()
    except Exception as e:
        logger.error(f"Error uploading to GCS: {e}")
        
    logger.info("Data Agent execution finished successfully.")

if __name__ == "__main__":
    asyncio.run(main())
