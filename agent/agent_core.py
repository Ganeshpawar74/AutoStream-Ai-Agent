"""
Agent Core - Main orchestration logic for the conversational AI agent.
Implements decision-making, state management, and action execution.

AGENT FLOW DIAGRAM:
====================

                        ┌─────────────────────┐
                        │  USER MESSAGE INPUT │
                        └──────────┬──────────┘
                                   │
                                   ▼
                        ┌─────────────────────┐
                        │ 1. DETECT INTENT    │
                        │ (GREETING, INQUIRY, │
                        │  HIGH_INTENT_LEAD)  │
                        └──────────┬──────────┘
                                   │
                    ┌──────────────┼──────────────┐
                    │              │              │
                    ▼              ▼              ▼
            ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
            │  GREETING    │  │  PRODUCT_    │  │  HIGH_INTENT │
            │  (RESPONSE)  │  │  INQUIRY     │  │  _LEAD       │
            │              │  │  (RAG)       │  │              │
            └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
                   │                 │                 │
                   │                 ▼                 ▼
                   │        ┌──────────────────┐  ┌──────────────┐
                   │        │ RETRIEVE CONTEXT │  │ ASK FOR LEAD │
                   │        │ FROM KNOWLEDGE   │  │ DETAILS      │
                   │        │ BASE             │  │              │
                   │        └──────┬───────────┘  └──────┬───────┘
                   │               │                    │
                   │               ▼                    ▼
                   │        ┌──────────────────┐  ┌──────────────────┐
                   │        │ GENERATE ANSWER  │  │ CHECK IF ALL LEAD│
                   │        │ USING LLM        │  │ FIELDS CAPTURED  │
                   │        └──────┬───────────┘  └──────┬───────────┘
                   │               │                    │
                   │               │                ┌───┴────┐
                   │               │                │        │
                   │               │                ▼        ▼
                   │               │            YES      NO
                   │               │            │        │
                   │               │            ▼        ▼
                   │               │        ┌────────┐  ┌──────────────┐
                   │               │        │ EXECUTE│  │ ASK FOR NEXT │
                   │               │        │ LEAD   │  │ MISSING FIELD│
                   │               │        │CAPTURE │  │              │
                   │               │        │ TOOL   │  └──────┬───────┘
                   │               │        └──┬─────┘         │
                   │               │           │               │
                   └───────────────┼───────────┼───────────────┘
                                   │           │
                                   ▼           ▼
                        ┌─────────────────────────────┐
                        │ 2. UPDATE STATE             │
                        │ - Add turn                  │
                        │ - Update lead info          │
                        │ - Update intent             │
                        └────────────┬────────────────┘
                                     │
                                     ▼
                        ┌──────────────────────────┐
                        │ 3. RETURN RESPONSE +     │
                        │ UPDATED STATE            │
                        └──────────────────────────┘
"""

from typing import Dict, Any, Optional, Tuple
from agent.state_manager import StateManager
from agent.conversation_state import ConversationState
from intent.intent_classifier import IntentClassifier
from rag.retriever import Retriever
from rag.rag_answer import generate_answer
from tools.tool_guard import can_execute_lead_capture
from tools.tools import mock_lead_capture
from utils.logger import get_logger

logger = get_logger(__name__)


class AgentCore:
    """
    Core agent orchestrator that implements the conversation flow.
    
    Responsibilities:
    1. Detect user intent
    2. Decide on action (greet, answer, collect lead)
    3. Retrieve relevant context (RAG)
    4. Generate responses
    5. Manage state transitions
    6. Execute tools when appropriate
    """

    def __init__(self):
        """Initialize the agent core with required components."""
        self.intent_classifier = IntentClassifier()
        self.rag_retriever = Retriever()
        
        logger.info("AgentCore initialized")

    def process_user_input(
        self,
        user_message: str,
        state_manager: StateManager
    ) -> Tuple[str, StateManager]:
        """
        Process user input and generate agent response.
        
        Main entry point for the agent.
        
        Args:
            user_message: User's input text
            state_manager: StateManager object with current state
            
        Returns:
            Tuple of (agent_response, updated_state_manager)
        """
        
        logger.info(f"Processing user input: {user_message[:50]}...")
        
        state = state_manager.get_state()
        
        # LEAD_CAPTURE mode: Bypass intent classification entirely
        if state.conversation_mode == "LEAD_CAPTURE":
            logger.debug("In LEAD_CAPTURE mode, bypassing intent classification")
            agent_response = self._handle_lead_capture_input(user_message, state_manager)
            
            # Update state (no intent in LEAD_CAPTURE mode)
            state_manager.add_turn(
                user_message=user_message,
                agent_response=agent_response,
                detected_intent=None
            )
            
            # Attempt tool execution if conditions met
            self._attempt_tool_execution(state_manager)
            
            return agent_response, state_manager
        
        # DISCOVERY mode: Normal flow with intent classification
        # Step 1: Detect intent
        detected_intent = self._detect_intent(user_message)
        
        # Step 1b: Upgrade intent if confirmation phrases detected
        detected_intent = self._upgrade_intent_on_confirmation(user_message, detected_intent)
        
        # Step 2: Route based on intent
        agent_response = self._route_and_respond(
            user_message,
            detected_intent,
            state_manager
        )
        
        # Step 3: Update state
        state_manager.add_turn(
            user_message=user_message,
            agent_response=agent_response,
            detected_intent=detected_intent
        )
        
        # Step 4: Attempt tool execution if conditions met
        self._attempt_tool_execution(state_manager)
        
        return agent_response, state_manager

    def _detect_intent(self, user_message: str) -> str:
        """
        Detect the user's intent from their message.
        
        Args:
            user_message: User input text
            
        Returns:
            Detected intent string (GREETING, PRODUCT_INQUIRY, HIGH_INTENT_LEAD)
        """
        logger.debug("Detecting intent...")
        
        # TODO: Replace with actual LLM intent classifier
        # For now, use simple keyword-based detection
        intent = self._simple_intent_detection(user_message)
        
        logger.info(f"Detected intent: {intent}")
        return intent

    def _simple_intent_detection(self, user_message: str) -> str:
        """
        Simple keyword-based intent detection (placeholder for LLM).
        
        Args:
            user_message: User input text
            
        Returns:
            Detected intent
        """
        message_lower = user_message.lower()
        
        # Greeting keywords
        greeting_keywords = {
            "hi", "hello", "hey", "greetings", "good morning",
            "good afternoon", "good evening", "howdy"
        }
        
        # Purchase intent keywords
        purchase_keywords = {
            "sign up", "subscribe", "upgrade", "start", "want to",
            "ready to", "let's go", "count me in", "i want",
            "how do i", "how to", "setup", "get started"
        }
        
        # Check for purchase intent first (highest priority)
        for keyword in purchase_keywords:
            if keyword in message_lower:
                return "HIGH_INTENT_LEAD"
        
        # Check for greetings
        for keyword in greeting_keywords:
            if message_lower.startswith(keyword):
                return "GREETING"
        
        # Default to product inquiry
        return "PRODUCT_INQUIRY"

    def _extract_and_update_lead_info(self, user_message: str, state_manager: StateManager) -> None:
        """
        Extract lead information from user message and update state.
        
        Intelligently identifies which field the user is answering based on
        what information is already captured.
        
        Args:
            user_message: User's input message
            state_manager: Current state manager
        """
        state = state_manager.get_state()
        
        # Only extract if we're collecting lead details
        if state.lead_capture_complete:
            return
        
        # Determine which field is expected based on what's missing
        if not state.lead.name and state.lead.email is None and state.lead.platform is None:
            # First missing field is name - check awaiting_field first
            if state.awaiting_field != "name":
                logger.debug(f"Skipping name extraction: awaiting_field is '{state.awaiting_field}', not 'name'")
                return
            
            # Check if input is a confirmation phrase
            if self._is_confirmation_phrase(user_message):
                logger.debug(f"Confirmation phrase detected instead of name: {user_message}")
                # Don't extract, will prompt again for name in _handle_high_intent_lead
                return
            
            logger.debug(f"Extracting name from message: {user_message[:50]}")
            state_manager.update_lead_info(name=user_message.strip())
            
        elif state.lead.name and not state.lead.email and state.lead.platform is None:
            # Second missing field is email
            logger.debug(f"Extracting email from message: {user_message[:50]}")
            state_manager.update_lead_info(email=user_message.strip())
            
        elif state.lead.name and state.lead.email and not state.lead.platform:
            # Third missing field is platform
            logger.debug(f"Extracting platform from message: {user_message[:50]}")
            state_manager.update_lead_info(platform=user_message.strip())

    def _is_confirmation_phrase(self, user_message: str) -> bool:
        """
        Check if user message is a confirmation phrase.
        
        Args:
            user_message: User's input message
            
        Returns:
            True if message is a confirmation phrase, False otherwise
        """
        message_lower = user_message.lower().strip()
        
        confirmation_phrases = {
            "yes", "yeah", "yep", "ok", "okay", "sure", "definitely",
            "absolutely", "ready", "let's go", "let's do it", "count me in",
            "sign me up", "get started", "start now", "i'm ready",
            "let's start", "let's begin", "go ahead", "proceed"
        }
        
        # Check exact matches or starting phrases
        if message_lower in confirmation_phrases:
            return True
        
        # Also check for "how to get started" and similar patterns that should NOT be saved as name
        if "how to" in message_lower and ("get started" in message_lower or "start" in message_lower):
            return True
        
        return False

    def _upgrade_intent_on_confirmation(self, user_message: str, detected_intent: str) -> str:
        """
        Upgrade intent to HIGH_INTENT_LEAD based on confirmation phrases.
        
        Rule-based logic to detect when user confirms readiness to take action,
        even if initial intent detection didn't catch it.
        
        Args:
            user_message: User input text
            detected_intent: The initially detected intent
            
        Returns:
            Upgraded or original intent
        """
        message_lower = user_message.lower().strip()
        
        # Confirmation phrases that indicate purchase/action intent
        confirmation_phrases = {
            "yes", "yeah", "yep", "ok", "okay", "sure", "definitely",
            "absolutely", "ready", "let's go", "let's do it", "count me in",
            "sign me up", "get started", "start now", "i'm ready",
            "let's start", "let's begin", "go ahead", "proceed"
        }
        
        # Check if message matches or contains confirmation phrases
        for phrase in confirmation_phrases:
            if message_lower == phrase or message_lower.startswith(phrase):
                logger.debug(f"Confirmation phrase detected: '{phrase}' - Upgrading to HIGH_INTENT_LEAD")
                return "HIGH_INTENT_LEAD"
        
        return detected_intent

    def _matches_lead_field_pattern(self, user_message: str) -> bool:
        """
        Check if user message matches email or platform patterns.
        
        Patterns checked:
        - Email pattern (contains @ and domain)
        - Known creator platforms (YouTube, Instagram, TikTok, Twitch)
        
        Args:
            user_message: User input text
            
        Returns:
            True if message matches lead field patterns, False otherwise
        """
        message_lower = user_message.lower().strip()
        
        # Check for email pattern (simple pattern with @ and a dot)
        if "@" in message_lower and "." in message_lower:
            # Basic email validation
            parts = message_lower.split("@")
            if len(parts) == 2 and parts[0] and "." in parts[1]:
                logger.debug(f"Email pattern detected: {user_message}")
                return True
        
        # Check for known creator platforms
        known_platforms = {
            "youtube", "instagram", "tiktok", "twitch", 
            "yt", "ig", "tik tok"
        }
        
        for platform in known_platforms:
            if message_lower == platform or platform in message_lower:
                logger.debug(f"Platform pattern detected: {user_message}")
                return True
        
        return False

    def _route_and_respond(
        self,
        user_message: str,
        detected_intent: str,
        state_manager: StateManager
    ) -> str:
        """
        Route to appropriate response handler based on intent.
        
        Args:
            user_message: User input text
            detected_intent: Detected intent
            state_manager: Current state manager
            
        Returns:
            Generated agent response
        """
        logger.debug(f"Routing to handler for intent: {detected_intent}")
        
        state = state_manager.get_state()
        
        # In COMPLETED mode, stop all routing
        if state.conversation_mode == "COMPLETED":
            logger.debug("Conversation COMPLETED, no further routing")
            return "Thank you for your interest. We'll be in touch soon!"
        
        # DISCOVERY mode - normal routing
        if detected_intent == "GREETING":
            return self._handle_greeting(state_manager)
        
        elif detected_intent == "PRODUCT_INQUIRY":
            return self._handle_product_inquiry(user_message, state_manager)
        
        elif detected_intent == "HIGH_INTENT_LEAD":
            # Transition to LEAD_CAPTURE mode
            state_manager.set_conversation_mode("LEAD_CAPTURE")
            state_manager.set_awaiting_field("name")
            state_manager.set_last_topic(None)
            logger.info("Transitioning to LEAD_CAPTURE mode")
            return self._handle_high_intent_lead(state_manager)
        
        else:
            # Fallback
            logger.warning(f"Unknown intent: {detected_intent}")
            return "I'm here to help. What can I do for you?"

    def _handle_lead_capture_input(self, user_message: str, state_manager: StateManager) -> str:
        """
        Handle user input strictly in LEAD_CAPTURE mode.
        
        Routes input based only on state.awaiting_field.
        No intent classification, no RAG, no topic questions.
        
        Args:
            user_message: User input
            state_manager: Current state manager
            
        Returns:
            Response asking for next field or success message
        """
        logger.debug("Handling input in LEAD_CAPTURE mode")
        
        state = state_manager.get_state()
        awaiting = state.awaiting_field
        
        # Handle each field in sequence
        if awaiting == "name":
            # Check if input is a confirmation phrase or invalid name
            if self._is_confirmation_phrase(user_message):
                logger.debug(f"Confirmation phrase detected instead of name, re-prompting")
                return "Great! I'd love to help you get started. What's your full name?"
            
            # Save name
            logger.info(f"Saving name: {user_message}")
            state_manager.update_lead_info(name=user_message.strip())
            state_manager.set_awaiting_field("email")
            
            return f"Thanks, {user_message.strip()}! What's your email address?"
        
        elif awaiting == "email":
            # Save email (basic validation already in update_lead_info)
            logger.info(f"Saving email: {user_message}")
            state_manager.update_lead_info(email=user_message.strip())
            state_manager.set_awaiting_field("platform")
            
            return (
                f"Perfect, {state.lead.name}! What creator platform do you primarily use?\n"
                "• YouTube\n"
                "• Instagram\n"
                "• TikTok\n"
                "• Twitch\n"
                "• Other"
            )
        
        elif awaiting == "platform":
            # Save platform
            logger.info(f"Saving platform: {user_message}")
            state_manager.update_lead_info(platform=user_message.strip())
            
            # Mark lead capture complete and transition to COMPLETED mode
            state_manager.set_awaiting_field(None)
            state_manager.set_conversation_mode("COMPLETED")
            
            logger.info("Lead capture complete, transitioning to COMPLETED mode")
            return "Thank you for providing all the details. Let me set you up!"
        
        else:
            # Should not reach here in normal flow
            logger.warning(f"Unexpected awaiting_field: {awaiting}")
            return "Thank you for your information!"

    def _handle_greeting(self, state_manager: StateManager) -> str:
        """
        Handle greeting intent.
        
        Args:
            state_manager: Current state manager
            
        Returns:
            Greeting response
        """
        logger.debug("Handling greeting intent")
        
        response = (
            "Hello! Welcome to AutoStream AI Agent. 👋\n\n"
            "We offer two plans:\n"
            "• Basic Plan: $29/month, 10 videos/month, 720p\n"
            "• Pro Plan: $79/month, unlimited videos, 4K, AI captions\n\n"
            "What can I help you with today?"
        )
        
        return response

    def _detect_topic_from_message(self, user_message: str) -> Optional[str]:
        """
        Detect the product topic from the user's message.
        
        Args:
            user_message: User input text
            
        Returns:
            Topic name ("pricing", "features", "support", "product") or None
        """
        message_lower = user_message.lower()
        
        if any(word in message_lower for word in ["price", "cost", "plan", "subscription", "affordable", "expensive"]):
            return "pricing"
        elif any(word in message_lower for word in ["feature", "capability", "include", "what can", "what do"]):
            return "features"
        elif any(word in message_lower for word in ["refund", "policy", "support", "help", "hour", "available", "guarantee"]):
            return "support"
        elif any(word in message_lower for word in ["product", "service", "tool", "platform", "about"]):
            return "product"
        
        return None

    def _get_topic_answer(self, topic: str) -> str:
        """
        Get a pre-formatted answer for a specific topic.
        
        Used when user re-asks about the same topic.
        
        Args:
            topic: The topic to provide an answer for
            
        Returns:
            Pre-formatted answer string
        """
        topic_answers = {
            "pricing": (
                "Here's our pricing information:\n\n"
                "• Basic Plan: $29/month, 10 videos/month, 720p resolution\n"
                "• Pro Plan: $79/month, unlimited videos, 4K resolution, AI captions\n\n"
                "Would you like to know more about features, or are you ready to get started?"
            ),
            "features": (
                "Our features include:\n\n"
                "• Video uploading and hosting\n"
                "• Customizable player\n"
                "• Analytics and insights\n"
                "• AI-powered captions (Pro)\n"
                "• Advanced security options (Pro)\n\n"
                "Would you like to know about pricing, or are you ready to get started?"
            ),
            "support": (
                "Support Information:\n\n"
                "• 24/7 email support\n"
                "• 30-day money-back guarantee\n"
                "• Easy account cancellation anytime\n"
                "• Community forums and documentation\n\n"
                "Would you like to know more, or are you ready to get started?"
            ),
            "product": (
                "AutoStream is a video hosting and streaming platform designed for creators.\n"
                "We help you host, manage, and monetize your video content with ease.\n\n"
                "Would you like to know about pricing, features, or support options?"
            )
        }
        
        return topic_answers.get(topic, "How can I help you further?")

    def _is_known_topic_query(self, user_message: str) -> bool:
        """
        Check if the user query is asking about a known topic.
        
        Known topics: pricing, features, support, getting started
        
        Args:
            user_message: User input text
            
        Returns:
            True if query is about a known topic, False otherwise
        """
        message_lower = user_message.lower()
        
        known_topic_keywords = {
            # Pricing
            "price", "cost", "plan", "subscription", "affordable", "expensive", "fee",
            # Features
            "feature", "capability", "include", "what can", "what do", "support",
            # Support/Policies
            "refund", "policy", "help", "hour", "available", "guarantee", "support",
            # Getting Started
            "get started", "how to", "setup", "sign up", "start", "begin", "register"
        }
        
        for keyword in known_topic_keywords:
            if keyword in message_lower:
                return True
        
        return False

    def _handle_product_inquiry(
        self,
        user_message: str,
        state_manager: StateManager
    ) -> str:
        """
        Handle product inquiry intent using RAG.
        
        Args:
            user_message: User query
            state_manager: Current state manager
            
        Returns:
            RAG-generated answer
        """
        logger.debug("Handling product inquiry intent with RAG")
        
        # Detect the topic from the user's message
        detected_topic = self._detect_topic_from_message(user_message)
        state = state_manager.get_state()
        
        # Check if this is a known topic query - respond directly without RAG
        if self._is_known_topic_query(user_message):
            logger.debug(f"Known topic query detected for topic: {detected_topic}")
            response = self._get_topic_answer(detected_topic) if detected_topic else self._get_topic_answer("product")
            
            # Update last_topic
            if detected_topic:
                state_manager.set_last_topic(detected_topic)
            
            return response
        
        # For free-form questions, use RAG
        logger.debug("Free-form question detected, using RAG")
        retrieved_context = self.rag_retriever.retrieve_as_text(user_message)
        
        # Fallback for vague queries with no relevant context
        if "No relevant information found" in retrieved_context:
            logger.debug("No relevant context found, using fallback response")
            
            # Check if user is asking about the same topic as last_topic
            if detected_topic and state.last_topic and detected_topic == state.last_topic:
                logger.debug(f"User is re-asking about topic: {detected_topic}")
                response = self._get_topic_answer(detected_topic)
            else:
                response = (
                    "I'd like to help! Could you tell me more specifically what you'd like to know about?\n\n"
                    "I can help with:\n"
                    "• Pricing and plan options (Basic vs Pro)\n"
                    "• Features and capabilities\n"
                    "• Support and policies\n"
                    "• How to get started\n\n"
                    "What topic interests you?"
                )
        else:
            # Generate answer using LLM with context
            # TODO: Replace generate_answer with actual LLM call
            response = (
                f"Based on our knowledge base:\n\n{retrieved_context}\n\n"
                "Would you like to know more, or are you ready to get started?"
            )
            
            # Update last_topic since we successfully answered a product question
            if detected_topic:
                state_manager.set_last_topic(detected_topic)
        
        return response

    def _handle_high_intent_lead(self, state_manager: StateManager) -> str:
        """
        Handle high intent lead (purchase intent).
        Collect lead details incrementally.
        
        Args:
            state_manager: Current state manager
            
        Returns:
            Response asking for lead details
        """
        logger.debug("Handling high intent lead")
        
        state = state_manager.get_state()
        
        # Check what information we already have
        missing_fields = []
        
        if not state.lead.name:
            missing_fields.append("name")
        if not state.lead.email:
            missing_fields.append("email")
        if not state.lead.platform:
            missing_fields.append("platform")
        
        # Generate response based on what's missing
        if not missing_fields:
            # All info collected - transition to COMPLETED mode
            state_manager.set_awaiting_field(None)
            state_manager.set_conversation_mode("COMPLETED")
            return "Thank you for providing all the details. Let me set you up!"
        
        elif missing_fields == ["name", "email", "platform"]:
            # First interaction - ask for name
            state_manager.set_awaiting_field("name")
            return "Great! I'd love to help you get started. What's your full name?"
        
        elif "name" not in missing_fields and "email" in missing_fields:
            # Have name, ask for email
            state_manager.set_awaiting_field("email")
            return f"Thanks, {state.lead.name}! What's your email address?"
        
        elif "name" not in missing_fields and "email" not in missing_fields and "platform" in missing_fields:
            # Have name and email, ask for platform
            state_manager.set_awaiting_field("platform")
            return (
                f"Perfect, {state.lead.name}! What creator platform do you primarily use?\n"
                "• YouTube\n"
                "• Instagram\n"
                "• TikTok\n"
                "• Twitch\n"
                "• Other"
            )
        
        else:
            # Fallback
            return "I'm collecting your details to get started. Could you provide the missing information?"

    def _attempt_tool_execution(self, state_manager: StateManager) -> bool:
        """
        Check if lead capture tool should be executed.
        
        Uses tool guard to validate execution conditions.
        
        Args:
            state_manager: Current state manager
            
        Returns:
            True if tool was executed, False otherwise
        """
        logger.debug("Attempting tool execution...")
        
        # Only run tool guard if current_intent is HIGH_INTENT_LEAD or lead collection has started
        state = state_manager.get_state()
        
        # Skip if lead capture is already complete
        if state.lead_capture_complete:
            logger.debug("Tool guard skipped: lead capture already complete")
            return False
        
        is_high_intent = state.current_intent == "HIGH_INTENT_LEAD"
        lead_collection_started = (
            state.lead.name or 
            state.lead.email or 
            state.lead.platform or 
            state.lead_capture_complete
        )
        
        if not (is_high_intent or lead_collection_started):
            logger.debug("Tool guard skipped: not HIGH_INTENT_LEAD and lead collection not started")
            return False
        
        # Check if lead capture can execute
        guard_result = can_execute_lead_capture(state_manager)
        
        if not guard_result["can_execute"]:
            logger.debug(f"Tool execution blocked: {guard_result['reason']}")
            return False
        
        # Execute lead capture tool
        try:
            lead_data = guard_result["lead_data"]
            
            logger.info("Executing lead capture tool...")
            
            result = mock_lead_capture(
                name=lead_data["name"],
                email=lead_data["email"],
                platform=lead_data["platform"]
            )
            
            # Mark lead as qualified
            state_manager.state.lead.is_qualified = True
            state_manager.set_next_action("close")
            
            logger.info("Lead capture tool executed successfully")
            return True
        
        except Exception as e:
            logger.error(f"Tool execution failed: {e}")
            return False


def agent_main(
    user_message: str,
    state_manager: Optional[StateManager] = None
) -> Tuple[str, StateManager]:
    """
    Main agent function - Standalone interface.
    
    Args:
        user_message: User input
        state_manager: Optional existing state manager. Creates new if not provided.
        
    Returns:
        Tuple of (agent_response, state_manager)
        
    Example:
        response, state = agent_main("Hi there!")
        print(response)
        
        response, state = agent_main("What's the Pro plan?", state)
        print(response)
    """
    
    # Initialize state manager if not provided
    if state_manager is None:
        state_manager = StateManager()
    
    # Initialize agent core
    agent = AgentCore()
    
    # Process input
    response, state_manager = agent.process_user_input(user_message, state_manager)
    
    return response, state_manager


if __name__ == "__main__":
    # Test the agent core
    
    print("\n" + "="*70)
    print("AGENT CORE - CONVERSATION SIMULATION")
    print("="*70)
    
    # Initialize state manager
    state_mgr = StateManager()
    
    # Simulate a real conversation
    conversation = [
        "Hi there!",
        "What's the difference between the plans?",
        "I want to sign up for the Pro plan",
        "My name is Sarah Johnson",
        "sarah.johnson@example.com",
        "Pro Plan"
    ]
    
    for i, user_input in enumerate(conversation, 1):
        print(f"\n{'─'*70}")
        print(f"TURN {i}: User Input")
        print(f"{'─'*70}")
        print(f"User: {user_input}")
        
        # Get agent response
        response, state_mgr = agent_main(user_input, state_mgr)
        
        print(f"\nAgent: {response}")
        
        # Show state snapshot
        print(f"\nState Summary:")
        print(f"  Current Intent: {state_mgr.state.current_intent}")
        print(f"  Lead Name: {state_mgr.state.lead.name or 'Not captured'}")
        print(f"  Lead Email: {state_mgr.state.lead.email or 'Not captured'}")
        print(f"  Lead Platform: {state_mgr.state.lead.platform or 'Not captured'}")
        print(f"  Capture Complete: {state_mgr.state.lead_capture_complete}")
        print(f"  Turn Count: {state_mgr.state.turn_count}")
    
    print("\n" + "="*70)
    print("FINAL CONVERSATION STATE")
    print("="*70)
    
    print(f"\nConversation ID: {state_mgr.state.conversation_id}")
    print(f"Total Turns: {state_mgr.state.turn_count}")
    print(f"Lead Capture Complete: {state_mgr.state.lead_capture_complete}")
    print(f"Lead Qualified: {state_mgr.state.lead.is_qualified}")
    print(f"Next Action: {state_mgr.state.next_action}")
    
    print("\n" + "="*70)
    print("AGENT DESIGN PRINCIPLES")
    print("="*70)
    print("""
1. INTENT-DRIVEN ROUTING
   - Detect intent from user message
   - Route to appropriate handler
   - Enables different response strategies per intent

2. RAG FOR PRODUCT INQUIRIES
   - Retrieve context from knowledge base
   - Generate answers grounded in facts
   - Prevents hallucination

3. INCREMENTAL LEAD CAPTURE
   - Collect one field at a time
   - Ask in natural conversation flow
   - Update state after each capture

4. TOOL GUARDS
   - Validate state before tool execution
   - Prevent premature actions
   - Ensure data quality

5. STATE MANAGEMENT
   - Track conversation history
   - Maintain lead details
   - Enable state transitions

6. LOGGING & DEBUGGING
   - Log all major decisions
   - Track state changes
   - Facilitate troubleshooting

7. GRACEFUL FALLBACKS
   - Default responses for edge cases
   - Error handling
   - Clear user communication
    """)
