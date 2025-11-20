from fastapi import APIRouter, Body, HTTPException, Depends
from langchain_core.messages import HumanMessage
from pydantic import BaseModel
from typing import List, Optional

from ..core.graph_builder import agent_graph
from ..core.agent_state import AgentState
from ...logger import setup_logger
from ..services.database import get_db  # Import the database dependency (though not directly used here)

log = setup_logger(__name__)


# --- Pydantic Schemas for API ---

class ChatRequest(BaseModel):
    """Schema for the incoming user message."""
    user_message: str
    session_id: Optional[str] = None  # For tracking long-running conversations (optional)


class ChatResponse(BaseModel):
    """Schema for the outgoing Agent response."""
    response_text: str
    session_id: Optional[str] = None
    full_history_length: int


# --- API Router Initialization ---

# Use a prefix that indicates this is an API endpoint
router = APIRouter(
    prefix="/chat",
    tags=["Agent Chat"],
)

# --- Conversation State Management (Simple In-Memory Store for Demo) ---
# NOTE: In a production system, this dictionary would be replaced by Redis or a database
# to maintain conversation state across requests and multiple users.
conversation_store = {}


def get_session_state(session_id: str) -> AgentState:
    """Retrieves or initializes a new AgentState for a session."""
    if session_id not in conversation_store:
        log.info(f"Initializing new conversation session: {session_id}")
        # Initialize with an empty message list and control flow set to None
        initial_state: AgentState = {
            "messages": [],
            "retrieved_documents": [],
            "tool_calls": [],
            "next_step": "",
        }
        conversation_store[session_id] = initial_state

    return conversation_store[session_id]


# --- API Endpoint ---

@router.post("/", response_model=ChatResponse)
async def chat_with_agent(
        request: ChatRequest,
        # Injecting the DB session here is a good practice for ensuring the connection
        # pool is initialized, even if the session isn't used by this router directly.
        # We yield it but don't use it: db: Session = Depends(get_db)
):
    """
    Receives a user message, runs the LangGraph agent, and returns the response.
    """
    log.info(f"Received message for session {request.session_id}: {request.user_message[:50]}...")

    # 1. Determine Session ID
    session_id = request.session_id if request.session_id else "default-session"

    # 2. Get the current state
    current_state = get_session_state(session_id)

    # 3. Append the new user message to the history
    user_message_obj = HumanMessage(content=request.user_message)
    current_state["messages"].append(user_message_obj)

    # 4. Run the LangGraph Agent
    try:
        # The LangGraph app.invoke() runs the entire defined workflow
        final_state = agent_graph.invoke(current_state)

        # 5. Extract the final response
        # The last message in the final state should be the AIMessage with the answer
        final_response_message = final_state["messages"][-1]

        if final_response_message.content:
            response_text = final_response_message.content
        else:
            # Fallback if the last message was a tool call that didn't complete synthesis
            response_text = "I encountered an issue synthesizing the final answer. Check logs."

        # 6. Update the persistent state store
        conversation_store[session_id] = final_state

        log.info(f"Agent turn complete. Final response length: {len(response_text)}")

        return ChatResponse(
            response_text=response_text,
            session_id=session_id,
            full_history_length=len(final_state["messages"])
        )

    except Exception as e:
        log.error(f"Error executing Agent Graph for session {session_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"An internal error occurred while processing the request: {e}"
        )