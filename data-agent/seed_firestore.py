"""Script to seed Cloud Firestore with generated JSON data."""
import json
import logging
from pathlib import Path
from google.cloud import firestore
from config import config

logger = logging.getLogger(__name__)

def seed_firestore():
    """Reads JSON files from the generated directory and batch uploads to Firestore."""
    logger.info(f"Connecting to Firestore database '{config.firestore_database}' in project '{config.gcp_project_id}'")
    db = firestore.Client(project=config.gcp_project_id, database=config.firestore_database)
    generated_dir = Path("generated")
    
    if not generated_dir.exists():
        logger.error("Generated directory does not exist. Run generate_data.py first.")
        return

    # Mapping of filename to collection name and ID field
    file_mappings = {
        "election_phases.json": ("election_phases", "phase_id"),
        "faqs.json": ("faqs", "faq_id"),
        "checklists.json": ("document_checklists", "checklist_id"),
        "knowledge_base.json": ("knowledge_base", "doc_id"),
        "sample_users.json": ("users", "uid"),
        # Milestone templates will be stored in a root collection to be copied later
        "milestones.json": ("milestones_templates", "milestone_id")
    }

    for filename, (collection_name, id_field) in file_mappings.items():
        file_path = generated_dir / filename
        if not file_path.exists():
            logger.warning(f"File {filename} not found. Skipping {collection_name} collection.")
            continue
            
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        logger.info(f"Seeding {len(data)} documents into collection '{collection_name}'...")
        
        # Batch write
        batch = db.batch()
        batch_count = 0
        total_count = 0
        
        for item in data:
            doc_id = item.get(id_field)
            if not doc_id:
                # If milestone template doesn't have a unique ID that includes persona, create one
                if collection_name == "milestones_templates" and "persona" in item:
                    doc_id = f"{item['persona']}_{item.get('milestone_id', 'unknown')}"
                else:
                    logger.warning(f"Item missing {id_field}, skipping: {item}")
                    continue
            
            # Firestore timestamps are typically handled by the SDK when we upload
            # But for simple generated data, keeping them as strings or converting to datetime
            # Gemini returns ISO8601 strings which Firestore can accept or we can let the frontend parse.
            
            doc_ref = db.collection(collection_name).document(doc_id)
            batch.set(doc_ref, item, merge=True) # Overwrite/merge
            batch_count += 1
            total_count += 1
            
            if batch_count >= 500: # Firestore batch limit
                batch.commit()
                logger.info(f"Committed batch of 500 to {collection_name}")
                batch = db.batch()
                batch_count = 0
                
        if batch_count > 0:
            batch.commit()
            logger.info(f"Committed final batch of {batch_count} to {collection_name}")
            
        logger.info(f"Successfully seeded {total_count} documents to {collection_name}.")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    seed_firestore()
