# Election Chat Assistant - Data Agent

The Data Agent is responsible for generating realistic synthetic election data using Gemini 2.5 Flash and seeding it into Cloud Firestore and Cloud Storage (GCS).

## Setup

1. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```

2. Ensure you have Google Cloud SDK installed and authenticated with `gcloud auth application-default login` with access to the target project.

3. Configuration is managed via `config.py` and environment variables.
   Defaults:
   - GCP Project: `pwvirtualweek2`
   - GCP Location: `asia-south1`
   - GCS Bucket: `electiondocuments-agent`
   - Firestore Database: `voteragent`

## Usage

To generate all synthetic data and upload it to Firestore and GCS automatically:

```bash
python generate_data.py
```

This will:
1. Call Gemini to generate data for `election_phases`, `faqs`, `checklists`, `milestones`, `knowledge_base`, and `sample_users`.
2. Save the results as JSON files in the `generated/` directory.
3. Seed the `voteragent` Firestore database.
4. Upload placeholder markdown documents to the `electiondocuments-agent` GCS bucket.

## Testing

Run unit tests with pytest:

```bash
pytest tests/
```
