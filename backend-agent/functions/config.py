"""Configuration management for Cloud Functions."""
import os
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)
# Configure logging for Cloud Functions
logging.basicConfig(level=logging.INFO)

@dataclass(frozen=True)
class Config:
    """Cloud Functions configuration from environment variables."""
    gcp_project_id: str = os.environ.get("GCP_PROJECT_ID", "pwvirtualweek2")
    gcp_location: str = os.environ.get("GCP_LOCATION", "us-central1")
    gemini_model: str = "gemini-2.5-flash"
    firestore_database: str = os.environ.get("FIRESTORE_DATABASE", "voteragent")
    # Secret Manager references would go here when needed
