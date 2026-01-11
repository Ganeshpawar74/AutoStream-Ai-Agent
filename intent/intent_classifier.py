"""
Intent Classifier - Classifies user messages into predefined intents using LLM.
Uses prompt engineering to force deterministic, strict output.
"""

from typing import Optional
from intent.intents import Intent
from utils.logger import get_logger

logger = get_logger(__name__)


# LLM Prompt Template
INTENT_CLASSIFICATION_PROMPT = """You are an intent classifier for a conversational AI agent.
Classify the user's message into exactly ONE of these intents:

1. GREETING - User is greeting the agent or initiating conversation (e.g., "Hi", "Hello", "Good morning")
2. PRODUCT_INQUIRY - User is asking about products, features, pricing, or capabilities (e.g., "What's included in the Pro plan?", "Do you have 4K support?")
3. HIGH_INTENT_LEAD - User shows strong purchase intent or wants to take action (e.g., "How do I sign up?", "I want to upgrade", "Start my free trial")

IMPORTANT RULES:
- You MUST respond with EXACTLY ONE intent label
- ONLY output one of these three: GREETING, PRODUCT_INQUIRY, HIGH_INTENT_LEAD
- Do NOT include any explanation, punctuation, or other text
- Do NOT use lowercase or variations

User message: "{user_message}"

Intent:"""


class IntentClassifier:
    """
    Classifies user messages into predefined intents.
    Uses LLM with strict prompt engineering for deterministic output.
    """

    def __init__(self):
        """Initialize the intent classifier."""
        logger.info("Intent Classifier initialized")

    def get_prompt(self, user_message: str) -> str:
        """
        Get the formatted prompt for LLM classification.
        
        Args:
            user_message: The user message to classify
            
        Returns:
            Formatted prompt ready for LLM
        """
        return INTENT_CLASSIFICATION_PROMPT.format(user_message=user_message)

    def classify_intent(self, user_message: str) -> Optional[str]:
        """
        Classify user message into one of the predefined intents.
        
        This function expects to be called with LLM output, or can be extended
        to call an LLM API directly.
        
        Args:
            user_message: The user message to classify
            
        Returns:
            One of: "GREETING", "PRODUCT_INQUIRY", "HIGH_INTENT_LEAD"
            Returns None if classification fails
            
        Example inputs and expected outputs:
            - "Hi there" -> GREETING
            - "Hello agent" -> GREETING
            - "What are your plans?" -> PRODUCT_INQUIRY
            - "Tell me about the Pro plan" -> PRODUCT_INQUIRY
            - "How do I upgrade?" -> HIGH_INTENT_LEAD
            - "I want to sign up now" -> HIGH_INTENT_LEAD
            - "Do you have AI captions?" -> PRODUCT_INQUIRY
            - "Start my subscription" -> HIGH_INTENT_LEAD
        """
        if not user_message or not user_message.strip():
            logger.warning("Empty user message provided for classification")
            return None

        logger.info(f"Classifying intent for: {user_message[:50]}...")

        # Get the prompt for LLM
        prompt = self.get_prompt(user_message)
        
        # TODO: Replace with actual LLM API call
        # Example: response = llm.generate(prompt)
        # For now, this demonstrates the structure
        
        logger.debug(f"Generated prompt:\n{prompt}")
        
        return None  # Placeholder until LLM integration

    def validate_intent(self, intent: str) -> bool:
        """
        Validate that the intent is one of the allowed values.
        
        Args:
            intent: The intent string to validate
            
        Returns:
            True if valid, False otherwise
        """
        return Intent.is_valid_intent(intent)

    def force_valid_intent(self, intent: str) -> Optional[str]:
        """
        Ensure the intent is valid, with fallback logic.
        
        This method handles LLM output that may be imperfect:
        - Strips whitespace
        - Converts to uppercase
        - Validates against allowed intents
        
        Args:
            intent: Raw intent from LLM
            
        Returns:
            Valid intent string or None if no match
        """
        if not intent:
            return None
        
        # Clean the intent string
        cleaned_intent = intent.strip().upper()
        
        # Check against valid intents
        if self.validate_intent(cleaned_intent):
            logger.debug(f"Intent validated: {cleaned_intent}")
            return cleaned_intent
        
        logger.warning(f"Invalid intent received: {intent}")
        return None


# Standalone function for convenience
def classify_intent(user_message: str) -> Optional[str]:
    """
    Standalone function to classify user message intent.
    
    Args:
        user_message: The user message to classify
        
    Returns:
        One of: "GREETING", "PRODUCT_INQUIRY", "HIGH_INTENT_LEAD"
        or None if classification fails
        
    Example:
        >>> classify_intent("Hi there!")
        "GREETING"
        
        >>> classify_intent("What's the Pro plan price?")
        "PRODUCT_INQUIRY"
        
        >>> classify_intent("I want to upgrade now")
        "HIGH_INTENT_LEAD"
    """
    classifier = IntentClassifier()
    return classifier.classify_intent(user_message)


if __name__ == "__main__":
    # Test the classifier
    classifier = IntentClassifier()
    
    print("\n" + "="*70)
    print("INTENT CLASSIFICATION PROMPT TEMPLATE")
    print("="*70)
    
    test_message = "What's included in the Pro plan?"
    prompt = classifier.get_prompt(test_message)
    print(prompt)
    
    print("\n" + "="*70)
    print("EXAMPLE INPUTS AND EXPECTED OUTPUTS")
    print("="*70)
    
    examples = [
        ("Hi there", "GREETING"),
        ("Hello, good morning", "GREETING"),
        ("What are your plans?", "PRODUCT_INQUIRY"),
        ("Tell me about the Pro plan", "PRODUCT_INQUIRY"),
        ("Do you support 4K?", "PRODUCT_INQUIRY"),
        ("How do I sign up?", "HIGH_INTENT_LEAD"),
        ("I want to upgrade to Pro", "HIGH_INTENT_LEAD"),
        ("Start my free trial", "HIGH_INTENT_LEAD"),
    ]
    
    for user_input, expected_output in examples:
        print(f"Input:    {user_input:40} | Expected: {expected_output}")
    
    print("\n" + "="*70)
    print("INTENT VALIDATION")
    print("="*70)
    
    test_intents = [
        "GREETING",
        "greeting",
        "PRODUCT_INQUIRY",
        "HIGH_INTENT_LEAD",
        "INVALID_INTENT",
        "greeting",
    ]
    
    for intent in test_intents:
        is_valid = classifier.validate_intent(intent)
        print(f"Intent: {intent:20} | Valid: {is_valid}")
