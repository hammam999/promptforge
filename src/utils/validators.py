"""Input validation utilities."""

from config.constants import MIN_INPUT_LENGTH, MAX_INPUT_LENGTH


def validate_project_idea(text: str) -> tuple[bool, str]:
    """Validate project idea input.
    
    Args:
        text: The project idea text to validate
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not text or not text.strip():
        return False, "Project idea cannot be empty"
    
    text_length = len(text.strip())
    
    if text_length < MIN_INPUT_LENGTH:
        return False, f"Project idea must be at least {MIN_INPUT_LENGTH} characters"
    
    if text_length > MAX_INPUT_LENGTH:
        return False, f"Project idea must not exceed {MAX_INPUT_LENGTH} characters"
    
    return True, ""


def validate_api_key(api_key: str) -> tuple[bool, str]:
    """Validate API key format.
    
    Args:
        api_key: The API key to validate
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not api_key:
        return False, "API key cannot be empty"
    
    if len(api_key) < 20:
        return False, "API key appears to be invalid (too short)"
    
    return True, ""
