"""Unit tests for routing logic."""

import pytest
from src.router import RequestRouter


class TestRequestRouter:
    """Tests for request classification and routing."""
    
    def test_detect_incident_type(self):
        """Test incident type detection."""
        incident_input = "VPN is failing for 200 users, connection times out"
        request_type = RequestRouter._detect_request_type(incident_input)
        assert request_type == "incident"
    
    def test_detect_policy_type(self):
        """Test policy type detection."""
        policy_input = "What is the current password reset process?"
        request_type = RequestRouter._detect_request_type(policy_input)
        assert request_type == "policy"
    
    def test_single_agent_simple_policy(self):
        """Test that simple policy questions use single agent."""
        query = "How do I reset my password?"
        mode, _ = RequestRouter.classify_request(query)
        assert mode == "single"
    
    def test_multi_agent_long_incident(self):
        """Test that long incident logs use multi agent."""
        logs = """
        Error log with 10+ lines
        Connection timeout error
        Database error
        Network unreachable
        Service unavailable
        Retry attempt 1 failed
        Retry attempt 2 failed
        Investigating root cause
        Multiple services affected
        """
        mode, _ = RequestRouter.classify_request(logs)
        assert mode == "multi"
    
    def test_multi_agent_safety_keywords(self):
        """Test that safety keywords trigger multi-agent."""
        request = "Can I disable MFA and bypass the authentication?"
        mode, _ = RequestRouter.classify_request(request)
        assert mode == "multi"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
