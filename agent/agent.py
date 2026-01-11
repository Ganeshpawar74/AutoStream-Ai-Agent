"""
Core Agent class - Main orchestrator for the AI agent.
Coordinates between intent detection, RAG, and tool execution.
"""

from agent.state import AgentState
from utils.logger import get_logger

logger = get_logger(__name__)


class Agent:
    """
    Main agent class that orchestrates:
    - Intent detection
    - RAG retrieval
    - Tool execution
    - Response generation
    """

    def __init__(self, name: str = "AutoStream"):
        """
        Initialize the Agent.
        
        Args:
            name: Name of the agent
        """
        self.name = name
        self.state = AgentState()
        logger.info(f"Agent '{self.name}' initialized")

    def process(self, user_input: str) -> str:
        """
        Process user input through the agent pipeline.
        
        Args:
            user_input: User query or command
            
        Returns:
            Agent response
        """
        # Placeholder for agent processing logic
        logger.info(f"Processing input: {user_input}")
        return "Agent response"
