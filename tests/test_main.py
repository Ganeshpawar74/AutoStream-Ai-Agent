"""
Basic tests for the AutoStream Agent application.
"""

import unittest
from agent.agent import Agent


class TestAgent(unittest.TestCase):
    """Test cases for Agent class."""

    def setUp(self):
        """Set up test fixtures."""
        self.agent = Agent()

    def test_agent_initialization(self):
        """Test that agent initializes correctly."""
        self.assertIsNotNone(self.agent)
        self.assertEqual(self.agent.name, "AutoStream")

    def test_agent_state(self):
        """Test agent state management."""
        self.assertIsNotNone(self.agent.state)
        self.agent.state.add_message("user", "Hello")
        self.assertEqual(len(self.agent.state.conversation_history), 1)


if __name__ == "__main__":
    unittest.main()
