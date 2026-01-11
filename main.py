"""
Main entry point for AutoStream AI Agent application.
CLI chat loop for interactive conversation with the agent.
"""

import sys
from agent.agent_core import AgentCore
from agent.state_manager import StateManager
from utils.logger import get_logger

logger = get_logger(__name__)


def print_banner():
    """Print welcome banner."""
    banner = """
╔══════════════════════════════════════════════════════════════════╗
║                   AutoStream AI Agent v0.1.0                    ║
║                                                                  ║
║  Smart conversational AI agent for sales and customer support   ║
║  Type 'quit' or 'exit' to end the conversation                 ║
║  Type 'status' to see conversation state                        ║
╚══════════════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_state_summary(state_manager: StateManager):
    """Print current conversation state summary."""
    state = state_manager.get_state()
    
    print("\n" + "─" * 70)
    print("CONVERSATION STATE")
    print("─" * 70)
    print(f"Conversation ID:      {state.conversation_id}")
    print(f"Total Turns:          {state.turn_count}")
    print(f"Current Intent:       {state.current_intent or 'Not detected'}")
    print(f"\nLead Information:")
    print(f"  Name:               {state.lead.name or 'Not captured'}")
    print(f"  Email:              {state.lead.email or 'Not captured'}")
    print(f"  Platform Interest:  {state.lead.platform or 'Not captured'}")
    print(f"  Capture Complete:   {state.lead_capture_complete}")
    print(f"  Qualified:          {state.lead.is_qualified}")
    print(f"\nAgent Status:")
    print(f"  Next Action:        {state.next_action}")
    print(f"  Should Qualify:     {state.should_qualify_lead}")
    print("─" * 70 + "\n")


def print_success_message():
    """Print lead capture success message."""
    success = """
╔══════════════════════════════════════════════════════════════════╗
║                    ✓ LEAD CAPTURED SUCCESSFULLY                 ║
║                                                                  ║
║  Your information has been recorded. We'll be in touch soon!   ║
║  Thank you for choosing AutoStream AI Agent.                    ║
╚══════════════════════════════════════════════════════════════════╝
"""
    print(success)


def handle_user_input(user_input: str, agent: AgentCore, state_manager: StateManager):
    """
    Process user input and generate agent response.
    
    Args:
        user_input: User's text input
        agent: AgentCore instance
        state_manager: StateManager instance
    """
    
    # Skip empty input
    if not user_input.strip():
        return
    
    # Handle special commands
    if user_input.lower() in ["quit", "exit"]:
        print("\nThank you for chatting with AutoStream Agent. Goodbye! 👋\n")
        sys.exit(0)
    
    if user_input.lower() == "status":
        print_state_summary(state_manager)
        return
    
    # Track lead completion before processing
    was_lead_complete_before = state_manager.state.lead_capture_complete
    
    # Process input through agent
    logger.info(f"Processing user input in main loop: {user_input[:50]}...")
    
    try:
        response, state_manager = agent.process_user_input(
            user_input,
            state_manager
        )
        
        # Print agent response
        print(f"\nAgent: {response}\n")
        
        # Check if lead capture just completed
        is_lead_complete_now = state_manager.state.lead_capture_complete
        
        if not was_lead_complete_before and is_lead_complete_now:
            print_success_message()
            logger.info("Lead capture completed in this turn")
        
        # Check if lead was just qualified (tool executed)
        if state_manager.state.lead.is_qualified:
            print("\n[Lead has been qualified and recorded in the system]\n")
    
    except Exception as e:
        logger.error(f"Error processing user input: {e}")
        print(f"\nSorry, I encountered an error: {e}")
        print("Please try again.\n")


def main():
    """
    Main function - Runs the CLI chat loop.
    
    Initializes:
    - AgentCore for conversation logic
    - StateManager for state persistence
    - CLI loop for user interactions
    """
    
    # Print banner
    print_banner()
    
    # Initialize components
    logger.info("Initializing AutoStream Agent...")
    
    agent = AgentCore()
    state_manager = StateManager()
    
    print("AutoStream Agent Initialized\n")
    print("(Type 'status' to see conversation state, or 'quit' to exit)\n")
    logger.info("Agent ready for conversation")
    
    # Main chat loop
    try:
        while True:
            # Prompt for user input
            user_input = input("You: ").strip()
            
            # Handle input
            handle_user_input(user_input, agent, state_manager)
    
    except KeyboardInterrupt:
        # Handle Ctrl+C gracefully
        print("\n\nConversation interrupted. Goodbye! 👋\n")
        logger.info("Conversation ended by user (Ctrl+C)")
        sys.exit(0)
    
    except EOFError:
        # Handle end of input (e.g., piped input)
        print("\nEnd of input. Goodbye! 👋\n")
        logger.info("Conversation ended (EOFError)")
        sys.exit(0)


if __name__ == "__main__":
    main()

