"""
Tool Guard - Safety checks before tool execution.
Ensures tools are only called when the agent is in the correct state.
Prevents premature lead capture, email sending, or other critical actions.
"""

from typing import Union, Dict, Any
from agent.conversation_state import ConversationState
from agent.state_manager import StateManager
from intent.intents import Intent
from utils.logger import get_logger

logger = get_logger(__name__)


def can_execute_lead_capture(
    state: Union[ConversationState, StateManager]
) -> Dict[str, Any]:
    """
    Check if lead capture tool can be executed.
    
    Validates:
    1. Current intent is HIGH_INTENT_LEAD (user wants to purchase)
    2. Name is captured
    3. Email is captured
    4. Platform interest is captured
    
    Args:
        state: ConversationState or StateManager object
        
    Returns:
        Dictionary with:
        - can_execute (bool): Whether tool execution is allowed
        - reason (str): Explanation of decision
        - missing_fields (list): Which required fields are missing (if any)
        - checks_passed (dict): Status of each validation check
        
    Example:
        >>> guard_result = can_execute_lead_capture(state)
        >>> if guard_result["can_execute"]:
        ...     mock_lead_capture(
        ...         state.lead.name,
        ...         state.lead.email,
        ...         state.lead.platform
        ...     )
    """
    
    # Extract the actual state object if StateManager is passed
    if isinstance(state, StateManager):
        actual_state = state.get_state()
    elif isinstance(state, ConversationState):
        actual_state = state
    else:
        error_msg = f"Invalid state type: {type(state)}"
        logger.error(error_msg)
        return {
            "can_execute": False,
            "reason": error_msg,
            "missing_fields": [],
            "checks_passed": {}
        }
    
    # Early return if lead capture is not complete
    if not actual_state.lead_capture_complete:
        logger.debug("Lead capture incomplete, tool guard check skipped")
        return {
            "can_execute": False,
            "reason": "Lead capture is not complete",
            "missing_fields": [],
            "checks_passed": {}
        }
    
    logger.info("Running tool guard checks for lead capture...")
    
    # Initialize checks dictionary
    checks_passed = {
        "intent_is_high_intent_lead": False,
        "name_captured": False,
        "email_captured": False,
        "platform_captured": False
    }
    
    missing_fields = []
    
    # CHECK 1: Intent must be HIGH_INTENT_LEAD
    intent_check = actual_state.current_intent == "HIGH_INTENT_LEAD"
    checks_passed["intent_is_high_intent_lead"] = intent_check
    
    if not intent_check:
        logger.warning(
            f"Intent check failed: expected HIGH_INTENT_LEAD, got {actual_state.current_intent}"
        )
    
    # CHECK 2: Name must be captured
    name_check = bool(actual_state.lead.name and actual_state.lead.name.strip())
    checks_passed["name_captured"] = name_check
    
    if not name_check:
        logger.warning("Name not captured")
        missing_fields.append("name")
    
    # CHECK 3: Email must be captured
    email_check = bool(actual_state.lead.email and actual_state.lead.email.strip())
    checks_passed["email_captured"] = email_check
    
    if not email_check:
        logger.warning("Email not captured")
        missing_fields.append("email")
    
    # CHECK 4: Platform must be captured
    platform_check = bool(actual_state.lead.platform and actual_state.lead.platform.strip())
    checks_passed["platform_captured"] = platform_check
    
    if not platform_check:
        logger.warning("Platform not captured")
        missing_fields.append("platform")
    
    # Determine if all checks passed
    all_checks_passed = all(checks_passed.values())
    
    # Generate reason message
    if all_checks_passed:
        reason = "All checks passed. Lead capture tool can execute."
        logger.info(reason)
    else:
        failed_checks = [k for k, v in checks_passed.items() if not v]
        reason = f"Tool execution blocked. Failed checks: {', '.join(failed_checks)}"
        logger.warning(reason)
    
    # Return guard result
    result = {
        "can_execute": all_checks_passed,
        "reason": reason,
        "missing_fields": missing_fields,
        "checks_passed": checks_passed,
        "lead_data": {
            "name": actual_state.lead.name,
            "email": actual_state.lead.email,
            "platform": actual_state.lead.platform
        }
    }
    
    return result


def can_execute_email_send(
    state: Union[ConversationState, StateManager]
) -> Dict[str, Any]:
    """
    Check if email sending tool can be executed.
    
    Validates:
    1. Name is captured
    2. Email is captured
    3. Lead capture has been completed (name, email, platform all present)
    
    Args:
        state: ConversationState or StateManager object
        
    Returns:
        Dictionary with execution status and validation results
    """
    
    # Extract the actual state object if StateManager is passed
    if isinstance(state, StateManager):
        actual_state = state.get_state()
    elif isinstance(state, ConversationState):
        actual_state = state
    else:
        error_msg = f"Invalid state type: {type(state)}"
        logger.error(error_msg)
        return {
            "can_execute": False,
            "reason": error_msg,
            "missing_fields": [],
            "checks_passed": {}
        }
    
    logger.info("Running tool guard checks for email sending...")
    
    # Initialize checks
    checks_passed = {
        "name_captured": False,
        "email_captured": False,
        "lead_capture_complete": False
    }
    
    missing_fields = []
    
    # CHECK 1: Name must be captured
    name_check = bool(actual_state.lead.name and actual_state.lead.name.strip())
    checks_passed["name_captured"] = name_check
    
    if not name_check:
        logger.warning("Name not captured for email send")
        missing_fields.append("name")
    
    # CHECK 2: Email must be captured
    email_check = bool(actual_state.lead.email and actual_state.lead.email.strip())
    checks_passed["email_captured"] = email_check
    
    if not email_check:
        logger.warning("Email not captured for email send")
        missing_fields.append("email")
    
    # CHECK 3: Lead capture must be complete
    capture_complete = actual_state.lead_capture_complete
    checks_passed["lead_capture_complete"] = capture_complete
    
    if not capture_complete:
        logger.warning("Lead capture not complete")
    
    # Determine if all checks passed
    all_checks_passed = all(checks_passed.values())
    
    # Generate reason
    if all_checks_passed:
        reason = "All checks passed. Email send tool can execute."
        logger.info(reason)
    else:
        failed_checks = [k for k, v in checks_passed.items() if not v]
        reason = f"Tool execution blocked. Failed checks: {', '.join(failed_checks)}"
        logger.warning(reason)
    
    result = {
        "can_execute": all_checks_passed,
        "reason": reason,
        "missing_fields": missing_fields,
        "checks_passed": checks_passed,
        "recipient_data": {
            "name": actual_state.lead.name,
            "email": actual_state.lead.email
        }
    }
    
    return result


def validate_tool_execution(
    tool_name: str,
    state: Union[ConversationState, StateManager]
) -> Dict[str, Any]:
    """
    Validate tool execution based on tool name.
    
    Routes to appropriate guard function based on tool.
    
    Args:
        tool_name: Name of the tool to execute (e.g., "lead_capture", "email_send")
        state: ConversationState or StateManager object
        
    Returns:
        Guard validation result
        
    Example:
        guard_result = validate_tool_execution("lead_capture", state)
        if guard_result["can_execute"]:
            # Execute tool
    """
    
    tool_guards = {
        "lead_capture": can_execute_lead_capture,
        "mock_lead_capture": can_execute_lead_capture,
        "email_send": can_execute_email_send,
        "mock_send_confirmation_email": can_execute_email_send,
    }
    
    if tool_name not in tool_guards:
        logger.warning(f"Unknown tool: {tool_name}")
        return {
            "can_execute": False,
            "reason": f"Unknown tool: {tool_name}",
            "missing_fields": [],
            "checks_passed": {}
        }
    
    guard_function = tool_guards[tool_name]
    return guard_function(state)


if __name__ == "__main__":
    # Test the tool guard
    
    from agent.state_manager import StateManager
    
    print("\n" + "="*70)
    print("TOOL GUARD - EXAMPLE USAGE")
    print("="*70)
    
    # Initialize state manager
    state_mgr = StateManager()
    
    # Test 1: Lead capture before high intent (should fail)
    print("\n" + "-"*70)
    print("Test 1: Lead Capture Guard - Before High Intent (Should FAIL)")
    print("-"*70)
    
    state_mgr.add_turn(
        user_message="Hi there",
        agent_response="Hello! How can I help?",
        detected_intent="GREETING"
    )
    
    result = can_execute_lead_capture(state_mgr)
    print(f"Can execute: {result['can_execute']}")
    print(f"Reason: {result['reason']}")
    print(f"Failed checks: {[k for k, v in result['checks_passed'].items() if not v]}")
    
    # Test 2: Lead capture with high intent but no lead info (should fail)
    print("\n" + "-"*70)
    print("Test 2: Lead Capture Guard - High Intent, No Lead Info (Should FAIL)")
    print("-"*70)
    
    state_mgr.add_turn(
        user_message="I want to sign up for Pro!",
        agent_response="Great! Let me get your details.",
        detected_intent="HIGH_INTENT_LEAD"
    )
    
    result = can_execute_lead_capture(state_mgr)
    print(f"Can execute: {result['can_execute']}")
    print(f"Reason: {result['reason']}")
    print(f"Missing fields: {result['missing_fields']}")
    
    # Test 3: Capture name only (should still fail)
    print("\n" + "-"*70)
    print("Test 3: Lead Capture Guard - Name Only (Should FAIL)")
    print("-"*70)
    
    state_mgr.update_lead_info(name="Sarah Johnson")
    
    result = can_execute_lead_capture(state_mgr)
    print(f"Can execute: {result['can_execute']}")
    print(f"Reason: {result['reason']}")
    print(f"Missing fields: {result['missing_fields']}")
    
    # Test 4: Capture name and email (should still fail)
    print("\n" + "-"*70)
    print("Test 4: Lead Capture Guard - Name + Email (Should FAIL)")
    print("-"*70)
    
    state_mgr.update_lead_info(email="sarah@example.com")
    
    result = can_execute_lead_capture(state_mgr)
    print(f"Can execute: {result['can_execute']}")
    print(f"Reason: {result['reason']}")
    print(f"Missing fields: {result['missing_fields']}")
    
    # Test 5: All fields captured (should PASS)
    print("\n" + "-"*70)
    print("Test 5: Lead Capture Guard - All Fields (Should PASS)")
    print("-"*70)
    
    state_mgr.update_lead_info(platform="Pro Plan")
    
    result = can_execute_lead_capture(state_mgr)
    print(f"Can execute: {result['can_execute']}")
    print(f"Reason: {result['reason']}")
    print(f"Missing fields: {result['missing_fields']}")
    print(f"Lead data: {result['lead_data']}")
    
    # Test 6: Email send guard
    print("\n" + "-"*70)
    print("Test 6: Email Send Guard - All Fields (Should PASS)")
    print("-"*70)
    
    result = can_execute_email_send(state_mgr)
    print(f"Can execute: {result['can_execute']}")
    print(f"Reason: {result['reason']}")
    print(f"Recipient data: {result['recipient_data']}")
    
    # Test 7: Generic tool validation
    print("\n" + "-"*70)
    print("Test 7: Generic Tool Validation")
    print("-"*70)
    
    result = validate_tool_execution("lead_capture", state_mgr)
    print(f"Tool: lead_capture")
    print(f"Can execute: {result['can_execute']}")
    
    result = validate_tool_execution("email_send", state_mgr)
    print(f"\nTool: email_send")
    print(f"Can execute: {result['can_execute']}")
    
    result = validate_tool_execution("unknown_tool", state_mgr)
    print(f"\nTool: unknown_tool")
    print(f"Can execute: {result['can_execute']}")
    
    print("\n" + "="*70)
    print("TOOL GUARD LOGIC")
    print("="*70)
    print("""
LEAD CAPTURE GUARD:
  ✓ Current intent must be HIGH_INTENT_LEAD
  ✓ Name must be captured and non-empty
  ✓ Email must be captured and non-empty
  ✓ Platform must be captured and non-empty
  
EMAIL SEND GUARD:
  ✓ Name must be captured and non-empty
  ✓ Email must be captured and non-empty
  ✓ Lead capture must be complete (all 3 fields)

BENEFITS:
  1. Prevents premature tool execution
  2. Ensures data quality before action
  3. Provides clear feedback on what's missing
  4. Logs all guard decisions for debugging
  5. Routes tools to appropriate guards
    """)
