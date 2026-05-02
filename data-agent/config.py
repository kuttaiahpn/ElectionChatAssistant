"""Configuration management using environment variables."""
import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

@dataclass(frozen=True)
class Config:
    """Application configuration loaded from environment variables."""
    gcp_project_id: str = os.environ.get("GCP_PROJECT_ID", "pwvirtualweek2")
    gcp_location: str = os.environ.get("GCP_LOCATION", "asia-south1") # Vertex AI in Mumbai as per instructions
    gcs_bucket_name: str = os.environ.get("GCS_BUCKET_NAME", "electiondocuments-agent")
    gemini_model: str = "gemini-2.5-flash"
    firestore_database: str = os.environ.get("FIRESTORE_DATABASE", "voteragent")

config = Config()
