"""API client for the Policy & Incident Copilot server."""

import requests
from typing import Dict, Optional
from urllib.parse import urljoin


class CopilotClient:
    """Client for the Policy & Incident Copilot API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize client with base URL."""
        self.base_url = base_url
        self.session = requests.Session()
    
    def ask_policy_question(
        self,
        question: str,
        override_mode: Optional[str] = None
    ) -> Dict:
        """Ask a policy question."""
        url = urljoin(self.base_url, "/v1/policy-question")
        data = {
            "question": question,
            "override_mode": override_mode
        }
        response = self.session.post(url, json=data)
        response.raise_for_status()
        return response.json()
    
    def report_incident(
        self,
        logs: str,
        override_mode: str = "multi"
    ) -> Dict:
        """Report an incident."""
        url = urljoin(self.base_url, "/v1/incident-report")
        data = {
            "logs": logs,
            "override_mode": override_mode
        }
        response = self.session.post(url, json=data)
        response.raise_for_status()
        return response.json()
    
    def process_request(
        self,
        input_text: str,
        request_type: str = "auto",
        override_mode: Optional[str] = None
    ) -> Dict:
        """Process a generic request."""
        url = urljoin(self.base_url, "/v1/process")
        data = {
            "input": input_text,
            "type": request_type,
            "override_mode": override_mode
        }
        response = self.session.post(url, json=data)
        response.raise_for_status()
        return response.json()
    
    def list_policies(self) -> Dict:
        """List available policy categories."""
        url = urljoin(self.base_url, "/v1/policies")
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()
    
    def list_incident_types(self) -> Dict:
        """List available incident types."""
        url = urljoin(self.base_url, "/v1/incidents/types")
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()
    
    def health_check(self) -> Dict:
        """Check API health."""
        url = urljoin(self.base_url, "/health")
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()


if __name__ == "__main__":
    # Example usage
    client = CopilotClient()
    
    # Check health
    print("Health check:", client.health_check())
    
    # Ask policy question
    result = client.ask_policy_question("What is the password reset process?")
    print("\nPolicy question result:", result)
    
    # Report incident
    incident = "VPN connection timeout errors, affecting multiple users"
    result = client.report_incident(incident)
    print("\nIncident report result:", result)
