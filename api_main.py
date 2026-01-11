from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
from fastapi.middleware.cors import CORSMiddleware
import uuid

# Import main for completeness (do not call main())
import main as cli_main  # imported to reflect the CLI module and for parity

from agent.agent_core import AgentCore
from agent.agent_core import agent_main  # fallback existing helper
from agent.state_manager import StateManager

# Create a singleton AgentCore instance to reuse across requests
agent = AgentCore()

app = FastAPI(title="AutoStream AI Agent API")

# Serve the web UI as static files under /web for convenience
from fastapi.staticfiles import StaticFiles

app.mount("/web", StaticFiles(directory="web_chat"), name="web_ui")

# Allow CORS for local testing - adjust origins for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store mapping conversation_id -> StateManager
sessions: Dict[str, StateManager] = {}


class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str


class ChatResponse(BaseModel):
    agent_message: str
    conversation_state: Dict[str, Any]
    conversation_id: str


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    # Validate input
    if not req.message or not req.message.strip():
        raise HTTPException(status_code=400, detail="Message must not be empty")

    # Retrieve or create session
    conv_id = req.conversation_id
    if conv_id and conv_id in sessions:
        state_manager = sessions[conv_id]
    elif conv_id and conv_id not in sessions:
        # unknown id - start a fresh session with that id
        state_manager = StateManager(conversation_id=conv_id)
        sessions[state_manager.state.conversation_id] = state_manager
        conv_id = state_manager.state.conversation_id
    else:
        # create a new session
        state_manager = StateManager()
        conv_id = state_manager.state.conversation_id
        sessions[conv_id] = state_manager

    # Forward to agent using singleton AgentCore instance
    try:
        # Use the singleton agent to process input (preserves any internal resources)
        agent_response, updated_state_manager = agent.process_user_input(req.message, state_manager)

        # Persist updated state manager (object is mutated in place)
        sessions[conv_id] = updated_state_manager

        return ChatResponse(
            agent_message=agent_response,
            conversation_state=updated_state_manager.get_state_snapshot(),
            conversation_id=conv_id
        )

    except Exception as e:
        # Log server-side error and return 500
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/state/{conversation_id}")
async def get_state(conversation_id: str):
    if conversation_id not in sessions:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return sessions[conversation_id].get_state_snapshot()


@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "API is healthy"}
