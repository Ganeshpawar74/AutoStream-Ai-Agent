"""
Tools module - Executable tools/actions for the agent.
Implements mock tools for lead capture, email sending, and other actions.
"""

from typing import Dict, Any
from utils.logger import get_logger

logger = get_logger(__name__)


def mock_lead_capture(name: str, email: str, platform: str) -> Dict[str, Any]:
    """
    Mock lead capture tool - Validates and captures lead information.
    
    In production, this would save to a database or CRM.
    Currently: validates input and prints confirmation.
    
    Args:
        name: Customer's full name (required, non-empty)
        email: Customer's email address (required, non-empty)
        platform: Product/plan interest (required, non-empty)
        
    Returns:
        Dictionary with capture status and confirmation message
        
    Raises:
        ValueError: If any required field is empty or None
        TypeError: If any field is not a string
        
    Example:
        result = mock_lead_capture(
            name="Sarah Johnson",
            email="sarah@example.com",
            platform="Pro Plan"
        )
        # Output: Lead captured successfully!
        #         Name: Sarah Johnson
        #         Email: sarah@example.com
        #         Platform: Pro Plan
    """
    
    # Validate input types
    if not isinstance(name, str):
        error_msg = f"name must be string, got {type(name).__name__}"
        logger.error(error_msg)
        raise TypeError(error_msg)
    
    if not isinstance(email, str):
        error_msg = f"email must be string, got {type(email).__name__}"
        logger.error(error_msg)
        raise TypeError(error_msg)
    
    if not isinstance(platform, str):
        error_msg = f"platform must be string, got {type(platform).__name__}"
        logger.error(error_msg)
        raise TypeError(error_msg)
    
    # Validate non-empty values
    if not name or not name.strip():
        error_msg = "name cannot be empty"
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    if not email or not email.strip():
        error_msg = "email cannot be empty"
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    if not platform or not platform.strip():
        error_msg = "platform cannot be empty"
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    # Basic email format validation
    if "@" not in email or "." not in email.split("@")[1]:
        error_msg = f"Invalid email format: {email}"
        logger.warning(error_msg)
        # Note: Don't raise here, just log as warning (LLM might generate imperfect emails)
    
    # Clean the data
    name = name.strip()
    email = email.strip()
    platform = platform.strip()
    
    # Print confirmation
    confirmation_msg = (
        f"\n{'='*60}\n"
        f"✓ LEAD CAPTURED SUCCESSFULLY\n"
        f"{'='*60}\n"
        f"Name:     {name}\n"
        f"Email:    {email}\n"
        f"Platform: {platform}\n"
        f"{'='*60}\n"
    )
    
    print(confirmation_msg)
    
    # Log the capture
    logger.info(f"Lead captured: {name} ({email}) - Interested in {platform}")
    
    # Return result object
    result = {
        "status": "success",
        "message": "Lead captured successfully",
        "lead": {
            "name": name,
            "email": email,
            "platform": platform
        },
        "timestamp": __import__("datetime").datetime.utcnow().isoformat()
    }
    
    return result


def mock_send_confirmation_email(email: str, name: str) -> Dict[str, Any]:
    """
    Mock email sending tool - Simulates sending confirmation email.
    
    In production, this would integrate with email service (SendGrid, etc).
    Currently: validates input and prints confirmation.
    
    Args:
        email: Recipient email address (required, non-empty)
        name: Recipient name (required, non-empty)
        
    Returns:
        Dictionary with send status
        
    Raises:
        ValueError: If any required field is empty
        
    Example:
        result = mock_send_confirmation_email(
            email="sarah@example.com",
            name="Sarah Johnson"
        )
        # Output: Confirmation email sent to sarah@example.com
    """
    
    # Validate inputs
    if not email or not email.strip():
        raise ValueError("email cannot be empty")
    
    if not name or not name.strip():
        raise ValueError("name cannot be empty")
    
    email = email.strip()
    name = name.strip()
    
    # Print confirmation
    confirmation_msg = (
        f"\n{'='*60}\n"
        f"📧 CONFIRMATION EMAIL SENT\n"
        f"{'='*60}\n"
        f"To:   {name} <{email}>\n"
        f"Subject: Welcome to our Pro Plan!\n"
        f"Body: Thank you for signing up. Check your email for details.\n"
        f"{'='*60}\n"
    )
    
    print(confirmation_msg)
    
    # Log the action
    logger.info(f"Confirmation email sent to {email} ({name})")
    
    # Return result
    result = {
        "status": "success",
        "message": f"Confirmation email sent to {email}",
        "recipient": {
            "name": name,
            "email": email
        },
        "timestamp": __import__("datetime").datetime.utcnow().isoformat()
    }
    
    return result


def get_available_tools() -> Dict[str, Dict[str, Any]]:
    """
    Get list of available tools for the agent.
    
    Returns:
        Dictionary of available tools with descriptions
    """
    return {
        "mock_lead_capture": {
            "name": "Lead Capture",
            "description": "Capture and validate lead information (name, email, platform)",
            "parameters": ["name", "email", "platform"],
            "function": mock_lead_capture
        },
        "mock_send_confirmation_email": {
            "name": "Send Email",
            "description": "Send confirmation email to captured lead",
            "parameters": ["email", "name"],
            "function": mock_send_confirmation_email
        }
    }


if __name__ == "__main__":
    # Test the tools
    
    print("\n" + "="*70)
    print("TOOLS MODULE - EXAMPLE USAGE")
    print("="*70)
    
    # Test 1: Valid lead capture
    print("\nTest 1: Valid Lead Capture")
    print("-"*70)
    
    try:
        result = mock_lead_capture(
            name="Sarah Johnson",
            email="sarah.johnson@example.com",
            platform="Pro Plan"
        )
        print(f"Result: {result}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test 2: Valid confirmation email
    print("\n\nTest 2: Send Confirmation Email")
    print("-"*70)
    
    try:
        result = mock_send_confirmation_email(
            email="sarah.johnson@example.com",
            name="Sarah Johnson"
        )
        print(f"Result: {result}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test 3: Empty name validation
    print("\n\nTest 3: Empty Name Validation (Should Fail)")
    print("-"*70)
    
    try:
        result = mock_lead_capture(
            name="",
            email="test@example.com",
            platform="Pro Plan"
        )
    except ValueError as e:
        print(f"✓ Caught expected error: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
    
    # Test 4: Empty email validation
    print("\n\nTest 4: Empty Email Validation (Should Fail)")
    print("-"*70)
    
    try:
        result = mock_lead_capture(
            name="John Doe",
            email="",
            platform="Basic Plan"
        )
    except ValueError as e:
        print(f"✓ Caught expected error: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
    
    # Test 5: Empty platform validation
    print("\n\nTest 5: Empty Platform Validation (Should Fail)")
    print("-"*70)
    
    try:
        result = mock_lead_capture(
            name="John Doe",
            email="john@example.com",
            platform=""
        )
    except ValueError as e:
        print(f"✓ Caught expected error: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
    
    # Test 6: None value validation
    print("\n\nTest 6: None Value Validation (Should Fail)")
    print("-"*70)
    
    try:
        result = mock_lead_capture(
            name=None,
            email="test@example.com",
            platform="Pro Plan"
        )
    except (ValueError, TypeError) as e:
        print(f"✓ Caught expected error: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
    
    # Test 7: Wrong type validation
    print("\n\nTest 7: Wrong Type Validation (Should Fail)")
    print("-"*70)
    
    try:
        result = mock_lead_capture(
            name=123,  # Should be string
            email="test@example.com",
            platform="Pro Plan"
        )
    except TypeError as e:
        print(f"✓ Caught expected error: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
    
    # Test 8: Whitespace-only name
    print("\n\nTest 8: Whitespace-Only Name Validation (Should Fail)")
    print("-"*70)
    
    try:
        result = mock_lead_capture(
            name="   ",  # Only whitespace
            email="test@example.com",
            platform="Pro Plan"
        )
    except ValueError as e:
        print(f"✓ Caught expected error: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
    
    # Test 9: Available tools
    print("\n\n" + "="*70)
    print("AVAILABLE TOOLS")
    print("="*70)
    
    tools = get_available_tools()
    for tool_key, tool_info in tools.items():
        print(f"\n{tool_info['name']}:")
        print(f"  Key: {tool_key}")
        print(f"  Description: {tool_info['description']}")
        print(f"  Parameters: {', '.join(tool_info['parameters'])}")
