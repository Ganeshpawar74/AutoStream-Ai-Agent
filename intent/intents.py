"""
Intent definitions for the conversational AI agent.
Defines all possible user intents that the agent can detect and handle.
"""

from enum import Enum


class Intent(Enum):
    """
    Enumeration of user intents for the conversational AI agent.
    """

    GREETING = "greeting"
    """
    User is greeting the agent or initiating conversation.
    Examples: "Hi", "Hello", "Good morning"
    """

    PRODUCT_INQUIRY = "product_inquiry"
    """
    User is asking questions about products, features, or pricing.
    Examples: "What's the difference between plans?", "Tell me about the Pro plan"
    """

    HIGH_INTENT_LEAD = "high_intent_lead"
    """
    User is showing strong purchase intent or requesting to take action.
    Examples: "How do I sign up?", "I want to upgrade to Pro", "Start my free trial"
    """

    @classmethod
    def get_all_intents(cls) -> list[str]:
        """
        Get all available intent values.
        
        Returns:
            List of intent string values
        """
        return [intent.value for intent in cls]

    @classmethod
    def is_valid_intent(cls, intent_value: str) -> bool:
        """
        Check if a string is a valid intent.
        
        Args:
            intent_value: The intent value to validate
            
        Returns:
            True if valid, False otherwise
        """
        return intent_value.lower() in cls.get_all_intents()


# Legacy constant-style access for backward compatibility
GREETING = "greeting"
PRODUCT_INQUIRY = "product_inquiry"
HIGH_INTENT_LEAD = "high_intent_lead"

# List of all intent values for easy iteration
ALL_INTENTS = [GREETING, PRODUCT_INQUIRY, HIGH_INTENT_LEAD]
