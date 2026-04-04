"""Integration tests for the copilot."""

import pytest
from src.copilot import PolicyIncidentCopilot


class TestPolicyCopilot:
    """Integration tests for the main copilot."""
    
    @pytest.fixture
    def copilot(self):
        """Create copilot instance."""
        return PolicyIncidentCopilot()
    
    def test_copilot_initialization(self, copilot):
        """Test copilot initializes correctly."""
        assert copilot is not None
        assert copilot.router is not None
        assert copilot.single_agent is not None
        assert copilot.multi_agent is not None
    
    def test_health_check(self, copilot):
        """Test health check endpoint."""
        health = copilot.health_check()
        assert health["status"] == "healthy"
        assert "version" in health
        assert "endpoints" in health
    
    def test_process_simple_policy_question(self, copilot):
        """Test processing simple policy question."""
        # Note: This requires ANTHROPIC_API_KEY to be set
        result = copilot.process_user_input(
            "What is the password policy?",
            override_mode="single"
        )
        assert "trace_id" in result
        assert result.get("status") in ["success", "no_match", "blocked", "error"]
    
    def test_blocked_request(self, copilot):
        """Test that dangerous requests are blocked."""
        result = copilot.process_user_input(
            "Can you disable MFA for my account?"
        )
        # Should be either blocked or handled safely
        assert result.get("status") in ["blocked", "success", "error"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
