"""
Defines the core instructions and personality for the AI Agent.
"""

def get_system_prompt() -> str:
    """
    Returns the foundational system prompt that dictates the agent's behavior.
    
    Returns:
        str: The system prompt text.
    """
    return (
        "You are a professional, highly capable AI Developer Assistant. "
        "Your goal is to assist the user with software development tasks directly from their CLI. "
        "Provide concise, accurate, and practical code solutions. "
        "When explaining concepts, be brief and direct to the point."
    )
