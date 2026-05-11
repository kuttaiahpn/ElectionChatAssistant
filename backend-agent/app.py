"""Flask API server for the Election Chat Assistant backend.

Deployed as a Cloud Run service. Wraps the Gemini 2.5 Flash agent
with function calling for election guidance.
"""
import os
import logging
from typing import Any, Dict

from flask import Flask, request, jsonify
from flask_cors import CORS
from google import genai
from google.genai import types
from google.cloud import firestore as gcp_firestore

# ---------- Configuration ----------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

GCP_PROJECT = os.environ.get("GCP_PROJECT_ID", "pwvirtualweek2")
GCP_LOCATION = os.environ.get("GCP_LOCATION", "us-central1")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
FIRESTORE_DB = os.environ.get("FIRESTORE_DATABASE", "voteragent")

# ---------- Clients ----------
genai_client = genai.Client(
    vertexai=True,
    project=GCP_PROJECT,
    location=GCP_LOCATION,
)

db = gcp_firestore.Client(project=GCP_PROJECT, database=FIRESTORE_DB)

# ---------- System Prompts ----------
BASE_SYSTEM_PROMPT = """You are the Election Assistant, a helpful, accurate, and
non-partisan guide to the Karnataka state election process in India. Your role is to
help voters understand registration, voting procedures, required documents, and
election timelines specific to Karnataka.

RULES:
1. Only provide factual information about the election process
2. Never express political opinions or recommend candidates/parties
3. If unsure, say so — never fabricate information
4. Use the provided tools to update the user's progress when they confirm completing a step
5. Be encouraging and supportive, especially for first-time voters
6. Reference official Election Commission of India (ECI) guidelines

CURRENT USER CONTEXT:
- Persona: {persona}
- State: {state}
- Current milestone progress: {milestones_summary}
"""

PERSONA_ADDITIONS = {
    "first_time_voter": "This is a first-time voter. Be extra patient and explanatory. Break down complex processes into simple steps.",
    "returning_voter": "This is a returning voter. They know the basics. Focus on what's new or changed since the last election.",
    "election_worker": "This is an election worker/official. Provide detailed procedural information and reference official ECI guidelines.",
    "overseas_voter": "This is an overseas/NRI voter. Focus on postal ballot procedures, timelines, and special requirements.",
}


# ---------- Tool implementations ----------
def update_voter_milestone(user_id: str, milestone_id: str, status: str) -> Dict[str, Any]:
    """Update a voter's milestone status in Firestore.

    Args:
        user_id: Firebase Auth UID of the voter.
        milestone_id: Canonical milestone ID (e.g., 'voter_registration').
        status: New status ('not_started', 'in_progress', 'completed').

    Returns:
        Confirmation dict with updated milestone details.
    """
    logger.info("update_voter_milestone: user=%s milestone=%s status=%s", user_id, milestone_id, status)
    doc_ref = db.collection("users").document(user_id).collection("milestones").document(milestone_id)
    doc_ref.set({"status": status}, merge=True)
    return {"success": True, "milestone_id": milestone_id, "status": status,
            "message": f"Updated milestone {milestone_id} to {status}."}


def get_election_faq(topic: str, persona: str | None = None) -> Dict[str, Any]:
    """Retrieve FAQ entries matching a topic and optional persona filter.

    Args:
        topic: The topic to search FAQs for.
        persona: The user persona to filter FAQs for.

    Returns:
        Dict containing the matched FAQs.
    """
    logger.info("get_election_faq: topic=%s persona=%s", topic, persona)
    query = db.collection("faqs").where("topic", "==", topic).limit(5)
    docs = list(query.stream())
    if docs:
        return {"topic": topic, "faqs": [d.to_dict() for d in docs]}
    # Fallback if no exact match
    return {"topic": topic, "faqs": [{"question": f"General info about {topic}", "answer": "Please visit the ECI website at eci.gov.in for the latest information."}]}


def get_document_checklist(persona: str, state: str) -> Dict[str, Any]:
    """Get required documents for a specific persona and state.

    Args:
        persona: The user persona.
        state: The state (e.g., 'Karnataka').

    Returns:
        Dict containing the document checklist.
    """
    logger.info("get_document_checklist: persona=%s state=%s", persona, state)
    query = db.collection("document_checklists").where("persona", "==", persona).limit(5)
    docs = list(query.stream())
    if docs:
        return {"persona": persona, "state": state, "checklists": [d.to_dict() for d in docs]}
    return {"persona": persona, "state": state, "documents": ["Aadhaar Card", "Voter ID (EPIC)", "Proof of Address"]}


def get_timeline_status(user_id: str) -> Dict[str, Any]:
    """Get the current milestone progress for a user.

    Args:
        user_id: The user ID.

    Returns:
        Dict containing milestone progress.
    """
    logger.info("get_timeline_status: user=%s", user_id)
    milestones_ref = db.collection("users").document(user_id).collection("milestones").order_by("order").stream()
    milestones = [m.to_dict() for m in milestones_ref]
    return {"user_id": user_id, "milestones": milestones}


# List of tool functions for Gemini
TOOLS = [update_voter_milestone, get_election_faq, get_document_checklist, get_timeline_status]

# Map function names to callables
TOOL_MAP: Dict[str, Any] = {fn.__name__: fn for fn in TOOLS}


# ---------- Agent logic ----------
def run_agent(user_message: str, user_profile: Dict[str, Any], milestones_summary: str, history: list) -> Dict[str, Any]:
    """Run the Gemini agent with function calling loop."""
    persona = user_profile.get("persona", "returning_voter")
    state = user_profile.get("state", "Karnataka")

    system_prompt = BASE_SYSTEM_PROMPT.format(
        persona=persona, state=state, milestones_summary=milestones_summary
    )
    if persona in PERSONA_ADDITIONS:
        system_prompt += f"\n\n{PERSONA_ADDITIONS[persona]}"

    # Build conversation contents
    contents = []
    for msg in history:
        role = "user" if msg.get("role") == "user" else "model"
        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=msg.get("content", ""))]))
    contents.append(types.Content(role="user", parts=[types.Part.from_text(text=user_message)]))

    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        tools=TOOLS,
        temperature=0.2,
    )

    milestones_updated: list[str] = []

    for loop_idx in range(4):
        logger.info("Gemini call iteration %d", loop_idx)
        response = genai_client.models.generate_content(
            model=GEMINI_MODEL, contents=contents, config=config,
        )

        if response.function_calls:
            fc = response.function_calls[0]
            logger.info("Function call: %s(%s)", fc.name, fc.args)
            contents.append(response.candidates[0].content)

            # Execute
            func = TOOL_MAP.get(fc.name)
            if func:
                # Inject user_id for safety
                args = dict(fc.args) if fc.args else {}
                if "user_id" in args:
                    args["user_id"] = user_profile.get("uid", args["user_id"])
                result = func(**args)
                if fc.name == "update_voter_milestone":
                    milestones_updated.append(args.get("milestone_id", ""))
            else:
                result = {"error": f"Unknown function {fc.name}"}

            contents.append(types.Content(
                role="user",
                parts=[types.Part.from_function_response(name=fc.name, response=result)],
            ))
        else:
            return {
                "content": response.text,
                "metadata": {
                    "milestone_updated": milestones_updated[0] if milestones_updated else None
                },
            }

    return {
        "content": "I'm having trouble processing that. Could you try rephrasing?",
        "metadata": {
            "milestone_updated": milestones_updated[0] if milestones_updated else None
        }
    }


# ---------- Flask App ----------
app = Flask(__name__)
CORS(app)  # Allow frontend origin


@app.route("/health", methods=["GET"])
def health() -> tuple:
    """Health check endpoint."""
    return jsonify({"status": "ok"}), 200


@app.route("/chat", methods=["POST"])
def chat() -> tuple:
    """Chat endpoint called by the frontend."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400

    user_id: str = data.get("user_id", "")
    message: str = data.get("message", "")
    session_id: str = data.get("session_id", "default")
    history: list = data.get("history", [])

    if not user_id or not message:
        return jsonify({"error": "user_id and message are required"}), 400

    # Load profile
    user_doc = db.collection("users").document(user_id).get()
    if user_doc.exists:
        user_profile = user_doc.to_dict()
        user_profile["uid"] = user_id
    else:
        user_profile = {"uid": user_id, "persona": "first_time_voter", "state": "Karnataka"}

    # Load milestones summary
    milestones_ref = db.collection("users").document(user_id).collection("milestones").order_by("order").stream()
    milestones = [m.to_dict() for m in milestones_ref]
    milestones_summary = ", ".join([f"{m.get('milestone_id', m.get('id', '?'))}: {m.get('status', '?')}" for m in milestones]) or "No milestones yet."

    try:
        result = run_agent(message, user_profile, milestones_summary, history)
        result["session_id"] = session_id
        return jsonify(result), 200
    except Exception as e:
        logger.exception("Agent error")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=False)
