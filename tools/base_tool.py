"""
Base Tool class - Template for implementing executable tools.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict
from utils.logger import get_logger

logger = get_logger(__name__)


class BaseTool(ABC):
    """
    Abstract base class for all tools.
    Tools are executable functions the agent can call.
    """

    def __init__(self, name: str, description: str):
        """
        Initialize the tool.
        
        Args:
            name: Tool name
            description: Tool description
        """
        self.name = name
        self.description = description

    @abstractmethod
    def execute(self, **kwargs: Any) -> Dict[str, Any]:
        """
        Execute the tool.
        
        Args:
            **kwargs: Tool-specific parameters
            
        Returns:
            Tool execution result
        """
        pass

    def __call__(self, **kwargs: Any) -> Dict[str, Any]:
        """Allow tool to be called directly."""
        logger.info(f"Executing tool: {self.name}")
        return self.execute(**kwargs)
