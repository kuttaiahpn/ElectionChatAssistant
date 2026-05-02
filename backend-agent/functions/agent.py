"""Gemini 2.5 Flash agent with function calling for election assistance."""
import logging
from typing import List, Dict, Any
from google import genai
from google.genai import types

from .config import Config
from .prompts import BASE_SYSTEM_PROMPT, PERSONA_ADDITIONS
from .models import ChatResponse
from . import tools as agent_tools

logger = logging.getLogger(__name__)

class ElectionAgent:
    """Orchestrates Gemini conversations with function calling."""
    
    def __init__(self, config: Config) -> None:
        self.client = genai.Client(
            vertexai=True,
            project=config.gcp_project_id,
            location=config.gcp_location,
        )
        self.model = config.gemini_model
        # Define available tools
        self.tools = [
            agent_tools.update_voter_milestone,
            agent_tools.get_election_faq,
            agent_tools.get_document_checklist,
            agent_tools.get_timeline_status
        ]
    
    async def chat(
        self,
        user_message: str,
        user_profile: Dict[str, Any],
        milestones: List[Dict[str, Any]],
        history: List[Dict[str, Any]],
        session_id: str
    ) -> ChatResponse:
        """Send a message to the agent and handle function calling loop."""
        system_prompt = self._build_system_prompt(user_profile, milestones)
        
        # Build contents from history + new message
        contents = []
        for msg in history:
            role = "user" if msg.get("role") == "user" else "model"
            contents.append(
                types.Content(role=role, parts=[types.Part.from_text(text=msg.get("content", ""))])
            )
        contents.append(
            types.Content(role="user", parts=[types.Part.from_text(text=user_message)])
        )

        milestones_updated = []
        
        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=self.tools,
            temperature=0.2,
        )
        
        loop_count = 0
        max_loops = 3
        
        while loop_count < max_loops:
            logger.info(f"Calling Gemini model (iteration {loop_count})")
            response = self.client.models.generate_content(
                model=self.model,
                contents=contents,
                config=config,
            )
            
            # Check if there's a function call
            if response.function_calls:
                function_call = response.function_calls[0]
                func_name = function_call.name
                func_args = function_call.args
                logger.info(f"Agent wants to call function: {func_name} with args {func_args}")
                
                # Append the model's function call response to history
                contents.append(response.candidates[0].content)
                
                # Execute the function
                func_result = {}
                if func_name == "update_voter_milestone":
                    # inject user_id implicitly if not provided or to ensure safety
                    # but tool expects it, so we pass it from args, ideally validate it
                    user_id = func_args.get("user_id", user_profile.get("uid", "unknown"))
                    func_result = agent_tools.update_voter_milestone(
                        user_id=user_id,
                        milestone_id=func_args.get("milestone_id"),
                        status=func_args.get("status")
                    )
                    milestones_updated.append(func_args.get("milestone_id"))
                elif func_name == "get_election_faq":
                    func_result = agent_tools.get_election_faq(
                        topic=func_args.get("topic"),
                        persona=func_args.get("persona", user_profile.get("persona"))
                    )
                elif func_name == "get_document_checklist":
                    func_result = agent_tools.get_document_checklist(
                        persona=func_args.get("persona", user_profile.get("persona")),
                        state=func_args.get("state", user_profile.get("state", "Karnataka"))
                    )
                elif func_name == "get_timeline_status":
                    user_id = func_args.get("user_id", user_profile.get("uid", "unknown"))
                    func_result = agent_tools.get_timeline_status(user_id=user_id)
                else:
                    func_result = {"error": f"Unknown function {func_name}"}

                # Append the tool's result to history
                contents.append(
                    types.Content(
                        role="user",
                        parts=[
                            types.Part.from_function_response(
                                name=func_name,
                                response=func_result
                            )
                        ]
                    )
                )
                loop_count += 1
            else:
                # Agent returned text response, break loop
                return ChatResponse(
                    reply=response.text,
                    milestones_updated=milestones_updated if milestones_updated else None,
                    session_id=session_id
                )
        
        # If max loops reached without returning text, return a fallback response
        logger.warning("Max function calling loops reached.")
        return ChatResponse(
            reply="I'm sorry, I'm having trouble processing that right now.",
            milestones_updated=milestones_updated if milestones_updated else None,
            session_id=session_id
        )

    def _build_system_prompt(self, profile: Dict[str, Any], milestones: List[Dict[str, Any]]) -> str:
        """Build persona-aware system prompt with current milestone context."""
        persona = profile.get("persona", "returning_voter")
        state = profile.get("state", "Karnataka")
        
        milestones_summary = ", ".join([f"{m.get('id')}: {m.get('status')}" for m in milestones])
        if not milestones_summary:
            milestones_summary = "No milestones tracked yet."
            
        prompt = BASE_SYSTEM_PROMPT.format(
            persona=persona,
            state=state,
            milestones_summary=milestones_summary
        )
        
        if persona in PERSONA_ADDITIONS:
            prompt += f"\n\n{PERSONA_ADDITIONS[persona]}"
            
        return prompt
