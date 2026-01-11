"""
Conversation State Schema - Models the state of a sales agent conversation.
Tracks conversation history, current intent, and lead capture information.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
from intent.intents import Intent


@dataclass
class ConversationTurn:
    """
    Represents a single turn in the conversation (user message + agent response).
    
    Fields:
        user_message: The user's input message
        agent_response: The agent's generated response
        timestamp: When this turn occurred (ISO 8601 format)
        detected_intent: Intent detected for this user message
        turn_number: Sequential turn number in conversation
    """
    user_message: str
    agent_response: str
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    detected_intent: Optional[str] = None
    turn_number: int = 0


@dataclass
class LeadInfo:
    """
    Lead/customer information captured during conversation.
    
    Fields:
        name: Customer's full name (e.g., "John Doe")
        email: Customer's email address (e.g., "john@example.com")
        platform: Which product/platform they're interested in
                 (e.g., "Basic Plan", "Pro Plan")
        phone: Optional phone number for follow-up
        company: Optional company name if B2B context
        captured_at: Timestamp when lead info was first captured
        is_qualified: Whether lead meets qualification criteria
    """
    name: Optional[str] = None
    email: Optional[str] = None
    platform: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    captured_at: Optional[str] = None
    is_qualified: bool = False

    def is_complete(self) -> bool:
        """
        Check if minimum lead info is captured (name, email, platform).
        
        Returns:
            True if core fields are filled, False otherwise
        """
        return all([self.name, self.email, self.platform])


@dataclass
class ConversationState:
    """
    Complete conversation state for a sales agent interaction.
    
    Tracks conversation history, user intent, lead details, and conversation metadata.
    Maintains a rolling window of last 5-6 turns for context in LLM prompts.
    """

    # Conversation History (Last 5-6 turns)
    conversation_history: List[ConversationTurn] = field(default_factory=list)
    """
    List of conversation turns. Maintains a rolling window of last 5-6 turns.
    Older turns are pruned to reduce token usage when sending to LLM.
    """

    # Current Intent
    current_intent: Optional[str] = None
    """
    The most recently detected user intent (GREETING, PRODUCT_INQUIRY, HIGH_INTENT_LEAD).
    Updated after each user message is processed.
    """

    # Lead Information
    lead: LeadInfo = field(default_factory=LeadInfo)
    """
    Lead/customer details captured during the conversation.
    """

    # Lead Capture Status
    lead_capture_complete: bool = False
    """
    True when all required lead info (name, email, platform) is captured.
    Used to determine if agent should attempt lead qualification or closure.
    """

    awaiting_field: Optional[str] = None
    """
    Tracks which lead field the agent is currently waiting for: "name", "email", or "platform".
    None if not actively collecting lead information.
    """

    last_topic: Optional[str] = None
    """
    The last product topic that was successfully answered to the user.
    Examples: "pricing", "features", "support", etc.
    """

    conversation_mode: str = "DISCOVERY"
    """
    Strict conversation mode: "DISCOVERY", "LEAD_CAPTURE", or "COMPLETED".
    Controls what the agent can do at each stage of the conversation.
    Initial mode is always "DISCOVERY".
    """

    # Conversation Metadata
    conversation_id: str = ""
    """Unique identifier for this conversation session."""

    session_start_time: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    """ISO 8601 timestamp of when conversation started."""

    last_interaction_time: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    """ISO 8601 timestamp of the last user message."""

    turn_count: int = 0
    """Total number of turns (user message + agent response pairs) in conversation."""

    # Agent Context
    should_qualify_lead: bool = False
    """Flag indicating the agent should move to lead qualification phase."""

    next_action: str = "greeting"
    """Suggested next action for agent (greeting, gather_info, qualify, close)."""

    # ========== STATE MANAGEMENT METHODS ==========

    def add_turn(self, user_message: str, agent_response: str, detected_intent: Optional[str] = None) -> None:
        """
        Add a conversation turn to history.
        Automatically maintains a rolling window of last 5-6 turns.
        
        Args:
            user_message: User's input
            agent_response: Agent's response
            detected_intent: Intent detected for this turn
        """
        self.turn_count += 1
        
        turn = ConversationTurn(
            user_message=user_message,
            agent_response=agent_response,
            detected_intent=detected_intent,
            turn_number=self.turn_count
        )
        
        self.conversation_history.append(turn)
        self.current_intent = detected_intent
        self.last_interaction_time = datetime.utcnow().isoformat()
        
        # Maintain rolling window of last 5-6 turns (10-12 messages)
        if len(self.conversation_history) > 6:
            self.conversation_history = self.conversation_history[-6:]

    def update_lead_info(self, **kwargs) -> None:
        """
        Update lead information.
        
        Args:
            **kwargs: Lead fields to update (name, email, platform, phone, company, etc.)
            
        Example:
            state.update_lead_info(name="John Doe", email="john@example.com")
        """
        for key, value in kwargs.items():
            if hasattr(self.lead, key):
                setattr(self.lead, key, value)
        
        # Update captured_at timestamp if first time capturing
        if self.lead.captured_at is None and self.lead.name:
            self.lead.captured_at = datetime.utcnow().isoformat()
        
        # Update lead capture completion status
        self.lead_capture_complete = self.lead.is_complete()

    def get_conversation_context(self) -> str:
        """
        Get formatted conversation history for LLM context.
        Returns last 5-6 turns as a formatted string.
        
        Returns:
            Formatted conversation history
        """
        if not self.conversation_history:
            return "No conversation history yet."
        
        context = "CONVERSATION HISTORY:\n\n"
        
        for turn in self.conversation_history:
            context += f"User: {turn.user_message}\n"
            context += f"Agent: {turn.agent_response}\n"
            if turn.detected_intent:
                context += f"[Intent: {turn.detected_intent}]\n"
            context += "\n"
        
        return context

    def get_lead_summary(self) -> str:
        """
        Get formatted lead information.
        
        Returns:
            Formatted lead details
        """
        summary = "LEAD INFORMATION:\n"
        summary += f"  Name: {self.lead.name or 'Not captured'}\n"
        summary += f"  Email: {self.lead.email or 'Not captured'}\n"
        summary += f"  Platform Interest: {self.lead.platform or 'Not captured'}\n"
        
        if self.lead.phone:
            summary += f"  Phone: {self.lead.phone}\n"
        if self.lead.company:
            summary += f"  Company: {self.lead.company}\n"
        
        summary += f"  Lead Capture Complete: {self.lead_capture_complete}\n"
        
        return summary

    def reset(self) -> None:
        """Reset conversation state for a new session."""
        self.conversation_history.clear()
        self.current_intent = None
        self.lead = LeadInfo()
        self.lead_capture_complete = False
        self.turn_count = 0
        self.session_start_time = datetime.utcnow().isoformat()
        self.last_interaction_time = datetime.utcnow().isoformat()
        self.should_qualify_lead = False
        self.next_action = "greeting"


if __name__ == "__main__":
    # Test the conversation state schema
    
    print("\n" + "="*70)
    print("CONVERSATION STATE SCHEMA - EXAMPLE USAGE")
    print("="*70)
    
    # Initialize a new conversation state
    state = ConversationState(conversation_id="conv_12345")
    
    print(f"\nInitial State:")
    print(f"  Conversation ID: {state.conversation_id}")
    print(f"  Turn Count: {state.turn_count}")
    print(f"  Lead Capture Complete: {state.lead_capture_complete}")
    print(f"  Current Intent: {state.current_intent}")
    
    # Simulate Turn 1: Greeting
    print("\n" + "-"*70)
    print("TURN 1: Greeting")
    print("-"*70)
    
    state.add_turn(
        user_message="Hi there!",
        agent_response="Hello! Welcome to our AI service. How can I help you today?",
        detected_intent="GREETING"
    )
    
    print(f"Turn Count: {state.turn_count}")
    print(f"Current Intent: {state.current_intent}")
    
    # Simulate Turn 2: Product Inquiry
    print("\n" + "-"*70)
    print("TURN 2: Product Inquiry")
    print("-"*70)
    
    state.add_turn(
        user_message="What's the difference between your plans?",
        agent_response="We offer Basic ($29/month, 10 videos) and Pro ($79/month, unlimited). Which interests you?",
        detected_intent="PRODUCT_INQUIRY"
    )
    
    print(f"Turn Count: {state.turn_count}")
    print(f"Current Intent: {state.current_intent}")
    
    # Simulate Turn 3: High Intent Lead - Start capturing lead info
    print("\n" + "-"*70)
    print("TURN 3: High Intent Lead - Capture Lead Info")
    print("-"*70)
    
    state.add_turn(
        user_message="The Pro plan sounds great. I'd like to sign up!",
        agent_response="Excellent! To get you started, I'll need a few details. What's your name?",
        detected_intent="HIGH_INTENT_LEAD"
    )
    
    state.should_qualify_lead = True
    state.next_action = "gather_info"
    
    print(f"Turn Count: {state.turn_count}")
    print(f"Current Intent: {state.current_intent}")
    print(f"Should Qualify Lead: {state.should_qualify_lead}")
    print(f"Next Action: {state.next_action}")
    
    # Simulate Turn 4: User provides name
    print("\n" + "-"*70)
    print("TURN 4: Capture Name")
    print("-"*70)
    
    state.add_turn(
        user_message="My name is Sarah Johnson",
        agent_response="Great to meet you, Sarah! And what's your email address?",
        detected_intent="PRODUCT_INQUIRY"
    )
    
    state.update_lead_info(name="Sarah Johnson")
    
    print(f"Lead Name: {state.lead.name}")
    print(f"Lead Capture Complete: {state.lead_capture_complete}")
    
    # Simulate Turn 5: User provides email
    print("\n" + "-"*70)
    print("TURN 5: Capture Email")
    print("-"*70)
    
    state.add_turn(
        user_message="It's sarah.johnson@email.com",
        agent_response="Perfect! So you're interested in our Pro Plan. Is that correct?",
        detected_intent="PRODUCT_INQUIRY"
    )
    
    state.update_lead_info(email="sarah.johnson@email.com", platform="Pro Plan")
    
    print(f"Lead Name: {state.lead.name}")
    print(f"Lead Email: {state.lead.email}")
    print(f"Lead Platform: {state.lead.platform}")
    print(f"Lead Capture Complete: {state.lead_capture_complete}")
    
    # Display final state
    print("\n" + "="*70)
    print("FINAL CONVERSATION STATE")
    print("="*70)
    
    print(f"\nConversation ID: {state.conversation_id}")
    print(f"Total Turns: {state.turn_count}")
    print(f"History Entries: {len(state.conversation_history)}")
    print(f"Lead Capture Complete: {state.lead_capture_complete}")
    print(f"Current Intent: {state.current_intent}")
    
    print("\n" + state.get_conversation_context())
    print(state.get_lead_summary())
    
    print("\n" + "="*70)
    print("SCHEMA EXPLANATION")
    print("="*70)
    print("""
CONVERSATIONTURN:
  - user_message: Exact text of user input
  - agent_response: Agent's generated response
  - timestamp: When turn occurred (ISO 8601)
  - detected_intent: GREETING, PRODUCT_INQUIRY, or HIGH_INTENT_LEAD
  - turn_number: Sequential counter (1, 2, 3...)

LEADINFO:
  - name: Customer name (required for capture complete)
  - email: Customer email (required for capture complete)
  - platform: Product/plan interest (required for capture complete)
  - phone, company: Optional additional fields
  - captured_at: When lead info was first recorded
  - is_qualified: Whether lead is sales-ready

CONVERSATIONSTATE:
  - conversation_history: List of ConversationTurn (rolling window, max 6 turns)
  - current_intent: Last detected intent (GREETING, PRODUCT_INQUIRY, HIGH_INTENT_LEAD)
  - lead: LeadInfo object with captured details
  - lead_capture_complete: Boolean flag for closure readiness
  - should_qualify_lead: Flag to trigger qualification phase
  - next_action: Suggested next step (greeting, gather_info, qualify, close)

KEY DESIGN DECISIONS:
  1. ROLLING WINDOW: Maintains last 5-6 turns to minimize LLM token usage
  2. DATACLASS: Type-safe, serializable, clear field definitions
  3. HELPER METHODS: add_turn(), update_lead_info(), get_conversation_context()
  4. COMPLETION TRACKING: lead_capture_complete flag for state transitions
  5. TIMESTAMPS: ISO 8601 format for interoperability
    """)
