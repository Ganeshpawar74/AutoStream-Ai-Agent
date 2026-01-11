"""
Agent state management - Tracks agent execution state and context.
"""

from typing import Any, Dict, List, Optional


class AgentState:
    """
    Manages the state of the agent during execution.
    Stores conversation history, context, and intermediate results.
    """

    def __init__(self):
        """Initialize agent state."""
        self.conversation_history: List[Dict[str, str]] = []
        self.context: Dict[str, Any] = {}
        self.tools_used: List[str] = []
        self.detected_intent: Optional[str] = None

    def add_message(self, role: str, content: str) -> None:
        """
        Add a message to conversation history.
        
        Args:
            role: 'user' or 'agent'
            content: Message content
        """
        self.conversation_history.append({"role": role, "content": content})

    def update_context(self, key: str, value: Any) -> None:
        """
        Update context with new key-value pair.
        
        Args:
            key: Context key
            value: Context value
        """
        self.context[key] = value

    def reset(self) -> None:
        """Reset agent state."""
        self.conversation_history.clear()
        self.context.clear()
        self.tools_used.clear()
        self.detected_intent = None
