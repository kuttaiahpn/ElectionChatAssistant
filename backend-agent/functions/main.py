"""Cloud Functions entry points for the Election Chat Assistant."""
import logging
from typing import Dict, Any

from firebase_admin import initialize_app, firestore
from firebase_functions import https_fn, identity_fn

from .config import Config
from .models import ChatRequest
from .agent import ElectionAgent

# Initialize logging
logger = logging.getLogger(__name__)

# Initialize Firebase Admin SDK
app = initialize_app()
db = firestore.client()

# Initialize configuration and agent
config = Config()
agent = ElectionAgent(config)

@https_fn.on_call(region="us-central1", memory=512, timeout_sec=60)
def chat_with_agent(req: https_fn.CallableRequest) -> Dict[str, Any]:
    """Handle chat messages by invoking the Gemini agent."""
    if not req.auth:
        raise https_fn.HttpsError(
            code=https_fn.FunctionsErrorCode.UNAUTHENTICATED,
            message="User must be authenticated to use the chat assistant."
        )
    
    uid = req.auth.uid
    
    try:
        # Parse and validate request
        chat_req = ChatRequest(**req.data)
        
        # Load user profile and milestones
        user_doc = db.collection("users").document(uid).get()
        if not user_doc.exists:
            user_profile = {"uid": uid, "persona": "returning_voter", "state": "Karnataka"}
        else:
            user_profile = user_doc.to_dict()
            user_profile["uid"] = uid
            
        milestones_ref = db.collection("users").document(uid).collection("milestones").stream()
        milestones = [m.to_dict() for m in milestones_ref]
        
        # Load history (for simplicity here, we assume history is either passed or queried)
        # In a real app, query last 10 messages from a subcollection
        history_ref = db.collection("users").document(uid).collection("conversations").document(chat_req.session_id).collection("messages").order_by("timestamp", direction=firestore.Query.DESCENDING).limit(10).stream()
        history = []
        for msg in list(history_ref)[::-1]: # reverse to chronological
            history.append(msg.to_dict())
            
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        response = loop.run_until_complete(
            agent.chat(
                user_message=chat_req.message,
                user_profile=user_profile,
                milestones=milestones,
                history=history,
                session_id=chat_req.session_id
            )
        )
        
        # Save messages to history
        batch = db.batch()
        conv_ref = db.collection("users").document(uid).collection("conversations").document(chat_req.session_id)
        
        user_msg_ref = conv_ref.collection("messages").document()
        batch.set(user_msg_ref, {
            "role": "user",
            "content": chat_req.message,
            "timestamp": firestore.SERVER_TIMESTAMP
        })
        
        agent_msg_ref = conv_ref.collection("messages").document()
        batch.set(agent_msg_ref, {
            "role": "assistant",
            "content": response.reply,
            "timestamp": firestore.SERVER_TIMESTAMP
        })
        
        batch.commit()
        
        return response.model_dump()
        
    except Exception as e:
        logger.error(f"Error in chat_with_agent: {e}")
        raise https_fn.HttpsError(
            code=https_fn.FunctionsErrorCode.INTERNAL,
            message="An error occurred while processing the chat request."
        )

@identity_fn.before_user_created(region="us-central1")
def on_user_create(event: identity_fn.AuthBlockingEvent) -> identity_fn.BeforeCreateResponse | None:
    """Initialize user profile and milestones on first auth."""
    uid = event.data.uid
    email = event.data.email
    logger.info(f"Creating profile for new user: {uid}")
    
    try:
        # Create default profile
        profile_data = {
            "email": email,
            "persona": "first_time_voter", # Default persona
            "state": "Karnataka",
            "created_at": firestore.SERVER_TIMESTAMP
        }
        db.collection("users").document(uid).set(profile_data)
        
        # Create default milestones
        default_milestones = [
            {"id": "voter_registration", "status": "not_started", "title": "Voter Registration"},
            {"id": "find_polling_booth", "status": "not_started", "title": "Find Polling Booth"},
            {"id": "cast_vote", "status": "not_started", "title": "Cast Vote"}
        ]
        
        batch = db.batch()
        for m in default_milestones:
            m_ref = db.collection("users").document(uid).collection("milestones").document(m["id"])
            batch.set(m_ref, m)
        batch.commit()
        
    except Exception as e:
        logger.error(f"Error initializing user {uid}: {e}")
        # Auth blocking functions should not fail the user creation unless strictly required
    
    return None

@https_fn.on_call(region="us-central1")
def get_election_info(req: https_fn.CallableRequest) -> Dict[str, Any]:
    """Get election phases information."""
    region = req.data.get("region", "Karnataka")
    
    try:
        phases_ref = db.collection("election_phases").where("region", "==", region).order_by("date").stream()
        phases = [p.to_dict() for p in phases_ref]
        return {"phases": phases}
    except Exception as e:
        logger.error(f"Error fetching election info for region {region}: {e}")
        raise https_fn.HttpsError(
            code=https_fn.FunctionsErrorCode.INTERNAL,
            message="Failed to fetch election information."
        )
