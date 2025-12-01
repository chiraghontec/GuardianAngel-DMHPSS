"""
Guardian Angel Agent Package
"""

from .agent import GuardianAngel, generate_response

# Export the main agent class
__all__ = ['GuardianAngel', 'generate_response']

# Create agent instance
root_agent = GuardianAngel()