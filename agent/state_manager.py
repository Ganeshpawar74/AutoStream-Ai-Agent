"""
State Manager - Manages conversation state persistence and updates.
Handles state initialization, updates, and transitions across conversation turns.
"""

from typing import Optional, Dict, Any
from agent.conversation_state import ConversationState, LeadInfo
from intent.intents import Intent
from utils.logger import get_logger

logger = get_logger(__name__)


class StateManager:
    """
    Manages conversation state throughout the agent lifecycle.
    
    Responsibilities:
    - Initialize conversation state
    - Update state after each user message
    - Incrementally store lead details
    - Ensure state persists across turns
    - Provide state snapshots and validation
    """

    def __init__(self, conversation_id: Optional[str] = None):
        """
        Initialize the state manager with a new conversation state.
        
        Args:
            conversation_id: Optional ID for the conversation.
                            If None, a unique ID will be generated.
        """
        # Generate conversation ID if not provided
        if conversation_id is None:
            import uuid
            conversation_id = f"conv_{uuid.uuid4().hex[:8]}"
        
        # Initialize conversation state
        self.state = ConversationState(conversation_id=conversation_id)
        
        logger.info(f"StateManager initialized with conversation_id: {conversation_id}")

    def add_turn(
        self,
        user_message: str,
        agent_response: str,
        detected_intent: Optional[str] = None
    ) -> None:
        """
        Add a conversation turn to the state.
        
        Automatically updates:
        - conversation_history (with rolling window)
        - turn_count
        - current_intent
        - last_interaction_time
        
        Args:
            user_message: User's input message
            agent_response: Agent's generated response
            detected_intent: Detected intent (GREETING, PRODUCT_INQUIRY, HIGH_INTENT_LEAD)
            
        Example:
            state_mgr.add_turn(
                user_message="What's your Pro plan?",
                agent_response="The Pro Plan costs $79/month...",
                detected_intent="PRODUCT_INQUIRY"
            )
        """
        logger.info(f"Adding turn {self.state.turn_count + 1}: {user_message[:50]}...")
        
        # Validate intent only if provided (skip for LEAD_CAPTURE mode where intent=None)
        if detected_intent is not None and not Intent.is_valid_intent(detected_intent):
            logger.warning(f"Invalid intent provided: {detected_intent}")
            detected_intent = None
        
        # Add the turn to state
        self.state.add_turn(user_message, agent_response, detected_intent)
        
        logger.debug(f"Turn added. Total turns: {self.state.turn_count}")

    def update_lead_info(self, **lead_fields) -> bool:
        """
        Incrementally update lead information.
        
        Only updates provided fields, leaving existing data intact.
        Automatically sets lead_capture_complete when all required fields are present.
        
        Args:
            **lead_fields: Lead fields to update
                          (name, email, platform, phone, company, is_qualified)
                          
        Returns:
            True if lead_capture_complete after update, False otherwise
            
        Example:
            # Capture name in turn 4
            state_mgr.update_lead_info(name="Sarah Johnson")
            
            # Capture email in turn 5
            state_mgr.update_lead_info(email="sarah@example.com")
            
            # Capture platform interest in turn 6
            state_mgr.update_lead_info(platform="Pro Plan")
            # Now lead_capture_complete = True
        """
        logger.info(f"Updating lead info with fields: {list(lead_fields.keys())}")
        
        # Track what fields were updated
        updated_fields = {k: v for k, v in lead_fields.items() if v is not None}
        
        # Log current lead state before update
        logger.debug(f"Current lead state: {self.state.lead}")
        
        # Update the lead info
        self.state.update_lead_info(**updated_fields)
        
        # Check if lead capture is now complete
        is_complete = self.state.lead_capture_complete
        
        logger.info(
            f"Lead info updated. "
            f"Capture complete: {is_complete} | "
            f"Lead: {self.state.lead.name}, {self.state.lead.email}, {self.state.lead.platform}"
        )
        
        return is_complete

    def get_state(self) -> ConversationState:
        """
        Get the current conversation state object.
        
        Returns:
            Current ConversationState
        """
        return self.state

    def get_state_snapshot(self) -> Dict[str, Any]:
        """
        Get a serializable snapshot of the current state.
        Useful for logging, debugging, or persistence.
        
        Returns:
            Dictionary representation of state
        """
        snapshot = {
            "conversation_id": self.state.conversation_id,
            "turn_count": self.state.turn_count,
            "current_intent": self.state.current_intent,
            "session_start_time": self.state.session_start_time,
            "last_interaction_time": self.state.last_interaction_time,
            "lead_capture_complete": self.state.lead_capture_complete,
            "should_qualify_lead": self.state.should_qualify_lead,
            "next_action": self.state.next_action,
            "conversation_history_length": len(self.state.conversation_history),
            "lead_info": {
                "name": self.state.lead.name,
                "email": self.state.lead.email,
                "platform": self.state.lead.platform,
                "phone": self.state.lead.phone,
                "company": self.state.lead.company,
                "is_qualified": self.state.lead.is_qualified,
            }
        }
        
        return snapshot

    def get_conversation_context(self) -> str:
        """
        Get formatted conversation history for LLM context.
        
        Returns:
            Formatted conversation history (last 5-6 turns)
        """
        return self.state.get_conversation_context()

    def get_lead_summary(self) -> str:
        """
        Get formatted lead information summary.
        
        Returns:
            Formatted lead details
        """
        return self.state.get_lead_summary()

    def check_lead_capture_complete(self) -> bool:
        """
        Check if lead capture is complete.
        
        Returns:
            True if name, email, and platform are all captured
        """
        return self.state.lead_capture_complete

    def set_next_action(self, action: str) -> None:
        """
        Set the suggested next action for the agent.
        
        Args:
            action: One of: "greeting", "gather_info", "qualify", "close", "handoff"
        """
        valid_actions = ["greeting", "gather_info", "qualify", "close", "handoff"]
        
        if action not in valid_actions:
            logger.warning(f"Invalid action: {action}. Valid actions: {valid_actions}")
            return
        
        self.state.next_action = action
        logger.info(f"Next action set to: {action}")

    def set_should_qualify_lead(self, should_qualify: bool) -> None:
        """
        Set flag indicating whether agent should qualify the lead.
        
        Args:
            should_qualify: True to trigger qualification phase
        """
        self.state.should_qualify_lead = should_qualify
        logger.info(f"Lead qualification flag set to: {should_qualify}")

    def set_awaiting_field(self, field_name: Optional[str]) -> None:
        """
        Set the lead field the agent is currently waiting for.
        
        Args:
            field_name: One of "name", "email", "platform", or None if not collecting
        """
        valid_fields = ["name", "email", "platform", None]
        
        if field_name not in valid_fields:
            logger.warning(f"Invalid field: {field_name}. Valid fields: {valid_fields}")
            return
        
        self.state.awaiting_field = field_name
        logger.debug(f"Awaiting field set to: {field_name}")

    def set_last_topic(self, topic: Optional[str]) -> None:
        """
        Set the last product topic that was successfully answered.
        
        Args:
            topic: The topic name (e.g., "pricing", "features", "support") or None
        """
        self.state.last_topic = topic
        logger.debug(f"Last topic set to: {topic}")

    def set_conversation_mode(self, mode: str) -> None:
        """
        Set the conversation mode.
        
        Args:
            mode: One of "DISCOVERY", "LEAD_CAPTURE", or "COMPLETED"
        """
        valid_modes = ["DISCOVERY", "LEAD_CAPTURE", "COMPLETED"]
        
        if mode not in valid_modes:
            logger.warning(f"Invalid mode: {mode}. Valid modes: {valid_modes}")
            return
        
        self.state.conversation_mode = mode
        logger.info(f"Conversation mode set to: {mode}")

    def is_lead_ready_for_qualification(self) -> bool:
        """
        Determine if lead is ready for qualification phase.
        
        Returns:
            True if lead capture is complete AND qualification hasn't occurred yet
        """
        return self.state.lead_capture_complete and self.state.current_intent == "HIGH_INTENT_LEAD"

    def is_lead_ready_for_closure(self) -> bool:
        """
        Determine if lead is ready for final closure/handoff.
        
        Returns:
            True if lead is captured, qualified, and has shown purchase intent
        """
        return (
            self.state.lead_capture_complete and
            self.state.lead.is_qualified and
            self.state.current_intent == "HIGH_INTENT_LEAD"
        )

    def reset_state(self) -> None:
        """
        Reset the conversation state for a new session.
        
        Clears all conversation history, lead info, and intents.
        Preserves conversation_id.
        """
        conversation_id = self.state.conversation_id
        self.state.reset()
        self.state.conversation_id = conversation_id
        
        logger.info(f"State reset for conversation: {conversation_id}")

    def export_state_json(self) -> str:
        """
        Export state as JSON string.
        
        Returns:
            JSON representation of state snapshot
        """
        import json
        snapshot = self.get_state_snapshot()
        return json.dumps(snapshot, indent=2, default=str)


if __name__ == "__main__":
    # Test the state manager
    
    print("\n" + "="*70)
    print("STATE MANAGER - EXAMPLE USAGE")
    print("="*70)
    
    # Initialize state manager
    state_mgr = StateManager()
    print(f"\nConversation ID: {state_mgr.state.conversation_id}")
    
    # Turn 1: Greeting
    print("\n" + "-"*70)
    print("TURN 1: Greeting")
    print("-"*70)
    
    state_mgr.add_turn(
        user_message="Hi there!",
        agent_response="Hello! Welcome. How can I help?",
        detected_intent="GREETING"
    )
    
    state_mgr.set_next_action("gather_info")
    print(f"State snapshot:\n{state_mgr.export_state_json()}")
    
    # Turn 2: Product Inquiry
    print("\n" + "-"*70)
    print("TURN 2: Product Inquiry")
    print("-"*70)
    
    state_mgr.add_turn(
        user_message="What's the Pro plan?",
        agent_response="Pro Plan: $79/month, unlimited videos, 4K, AI captions.",
        detected_intent="PRODUCT_INQUIRY"
    )
    
    print(f"Current intent: {state_mgr.state.current_intent}")
    
    # Turn 3: High Intent Lead - Start lead capture
    print("\n" + "-"*70)
    print("TURN 3: High Intent - Start Lead Capture")
    print("-"*70)
    
    state_mgr.add_turn(
        user_message="I want to sign up for Pro!",
        agent_response="Great! To get started, what's your name?",
        detected_intent="HIGH_INTENT_LEAD"
    )
    
    state_mgr.set_should_qualify_lead(True)
    state_mgr.set_next_action("gather_info")
    
    print(f"Should qualify lead: {state_mgr.state.should_qualify_lead}")
    print(f"Is ready for qualification: {state_mgr.is_lead_ready_for_qualification()}")
    
    # Turn 4: Capture name
    print("\n" + "-"*70)
    print("TURN 4: Capture Name")
    print("-"*70)
    
    state_mgr.add_turn(
        user_message="I'm Sarah Johnson",
        agent_response="Nice to meet you, Sarah! What's your email?",
        detected_intent="PRODUCT_INQUIRY"
    )
    
    is_complete = state_mgr.update_lead_info(name="Sarah Johnson")
    print(f"Lead name updated. Capture complete: {is_complete}")
    print(f"Current lead info: name={state_mgr.state.lead.name}")
    
    # Turn 5: Capture email
    print("\n" + "-"*70)
    print("TURN 5: Capture Email")
    print("-"*70)
    
    state_mgr.add_turn(
        user_message="sarah.johnson@email.com",
        agent_response="Perfect! So you want the Pro plan, correct?",
        detected_intent="PRODUCT_INQUIRY"
    )
    
    is_complete = state_mgr.update_lead_info(email="sarah.johnson@email.com")
    print(f"Lead email updated. Capture complete: {is_complete}")
    
    # Turn 6: Capture platform interest
    print("\n" + "-"*70)
    print("TURN 6: Capture Platform Interest")
    print("-"*70)
    
    state_mgr.add_turn(
        user_message="Yes, the Pro plan!",
        agent_response="Excellent! Let me set you up.",
        detected_intent="HIGH_INTENT_LEAD"
    )
    
    is_complete = state_mgr.update_lead_info(platform="Pro Plan")
    print(f"Lead platform updated. Capture complete: {is_complete}")
    
    # Check lead readiness
    print("\n" + "-"*70)
    print("LEAD READINESS CHECK")
    print("-"*70)
    
    print(f"Lead capture complete: {state_mgr.check_lead_capture_complete()}")
    print(f"Ready for qualification: {state_mgr.is_lead_ready_for_qualification()}")
    
    # Mark as qualified and check closure readiness
    state_mgr.state.lead.is_qualified = True
    print(f"Ready for closure: {state_mgr.is_lead_ready_for_closure()}")
    
    # Display final state
    print("\n" + "="*70)
    print("FINAL STATE SNAPSHOT")
    print("="*70)
    
    print(state_mgr.export_state_json())
    
    # Display conversation context and lead summary
    print("\n" + "="*70)
    print("CONVERSATION CONTEXT")
    print("="*70)
    
    print(state_mgr.get_conversation_context())
    
    print("\n" + "="*70)
    print("LEAD SUMMARY")
    print("="*70)
    
    print(state_mgr.get_lead_summary())
    
    print("\n" + "="*70)
    print("STATE MANAGER FEATURES")
    print("="*70)
    print("""
KEY METHODS:
  1. add_turn() - Add conversation turn and update state
  2. update_lead_info() - Incrementally capture lead details
  3. get_state_snapshot() - Serializable state for logging/persistence
  4. set_next_action() - Guide agent to next step (greeting, gather_info, qualify, close)
  5. is_lead_ready_for_qualification() - Check if ready for qualification phase
  6. is_lead_ready_for_closure() - Check if ready for final closure

STATE PERSISTENCE:
  - State remains in memory across turns
  - Rolling window maintains last 5-6 turns
  - Lead info captured incrementally (name → email → platform)
  - No external database yet (ready for integration)

VALIDATION:
  - Intent validation against allowed values
  - Lead capture completeness checking
  - Action validation (greeting, gather_info, qualify, close)
  - Ready-state checks for agent transitions
    """)
