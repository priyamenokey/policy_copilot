"""Policy and incident database retrieval module."""

import json
import os
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from src.logger import logger


@dataclass
class PolicyDocument:
    """Represents a policy document."""
    
    id: str
    title: str
    content: str
    version: str
    last_updated: str
    category: str
    citation: str


@dataclass
class IncidentTemplate:
    """Represents an incident triage template."""
    
    id: str
    name: str
    symptoms: List[str]
    severity_level: str
    initial_questions: List[str]
    resolution_steps: List[str]


class PolicyRetriever:
    """Retrieves policy documents and snippets."""
    
    def __init__(self, policy_db_path: str = "data/policies"):
        self.policy_db_path = policy_db_path
        self._cache: Dict[str, PolicyDocument] = {}
        self._load_policies()
    
    def _load_policies(self):
        """Load all policies from the database."""
        if not os.path.exists(self.policy_db_path):
            logger.warning(f"Policy database path not found: {self.policy_db_path}")
            return
        
        for filename in os.listdir(self.policy_db_path):
            if filename.endswith(".json"):
                filepath = os.path.join(self.policy_db_path, filename)
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                        doc = PolicyDocument(**data)
                        self._cache[doc.id] = doc
                        logger.debug(f"Loaded policy: {doc.id}")
                except Exception as e:
                    logger.error(f"Failed to load policy {filename}: {e}")
    
    def search(self, query: str, category: Optional[str] = None) -> List[PolicyDocument]:
        """
        Search for policies by keyword.
        
        Args:
            query: Search query
            category: Optional category filter
        
        Returns:
            List of matching policies
        """
        results = []
        query_lower = query.lower()
        
        for policy in self._cache.values():
            if category and policy.category != category:
                continue
            
            if (query_lower in policy.title.lower() or
                query_lower in policy.content.lower()):
                results.append(policy)
        
        logger.debug(f"Policy search for '{query}' found {len(results)} results")
        return results
    
    def get_by_id(self, policy_id: str) -> Optional[PolicyDocument]:
        """Get a specific policy by ID."""
        return self._cache.get(policy_id)
    
    def get_all_categories(self) -> List[str]:
        """Get all available policy categories."""
        categories = set()
        for policy in self._cache.values():
            categories.add(policy.category)
        return sorted(list(categories))


class IncidentAnalyzer:
    """Analyzes incident logs and performs triage."""
    
    def __init__(self, templates_path: str = "data/incident_templates"):
        self.templates_path = templates_path
        self._templates: Dict[str, IncidentTemplate] = {}
        self._load_templates()
    
    def _load_templates(self):
        """Load incident triage templates."""
        if not os.path.exists(self.templates_path):
            logger.warning(f"Incident templates path not found: {self.templates_path}")
            return
        
        for filename in os.listdir(self.templates_path):
            if filename.endswith(".json"):
                filepath = os.path.join(self.templates_path, filename)
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                        template = IncidentTemplate(**data)
                        self._templates[template.id] = template
                        logger.debug(f"Loaded incident template: {template.id}")
                except Exception as e:
                    logger.error(f"Failed to load template {filename}: {e}")
    
    def detect_incident_type(self, logs: str) -> List[Tuple[IncidentTemplate, float]]:
        """
        Detect incident type from logs.
        
        Returns:
            List of (template, confidence_score) sorted by confidence
        """
        logs_lower = logs.lower()
        matches: List[Tuple[IncidentTemplate, float]] = []
        
        for template in self._templates.values():
            confidence = 0.0
            total_symptoms = len(template.symptoms)
            
            if total_symptoms == 0:
                continue
            
            matched_symptoms = sum(
                1 for symptom in template.symptoms
                if symptom.lower() in logs_lower
            )
            confidence = matched_symptoms / total_symptoms
            
            if confidence > 0:
                matches.append((template, confidence))
        
        matches.sort(key=lambda x: x[1], reverse=True)
        logger.debug(f"Incident detection found {len(matches)} matching templates")
        return matches
    
    def analyze_logs(self, logs: str, max_results: int = 3) -> Dict:
        """
        Perform initial incident triage analysis.
        
        Args:
            logs: Incident logs to analyze
            max_results: Max number of incident types to suggest
        
        Returns:
            Incident analysis result
        """
        # Sanitize logs (remove sensitive content)
        sanitized_logs = logs[:2000]  # Limit size
        
        # Detect incident types
        matches = self.detect_incident_type(sanitized_logs)
        top_matches = matches[:max_results]
        
        # Build response
        analysis = {
            "timestamp": datetime.utcnow().isoformat(),
            "log_summary": self._summarize_logs(sanitized_logs),
            "suspected_incident_types": [
                {
                    "id": template.id,
                    "name": template.name,
                    "severity": template.severity_level,
                    "confidence": f"{score:.1%}",
                    "initial_questions": template.initial_questions,
                    "suggested_actions": template.resolution_steps[:3]
                }
                for template, score in top_matches
            ],
            "next_steps": self._get_next_steps(top_matches)
        }
        
        logger.info(f"Incident analysis completed with {len(analysis['suspected_incident_types'])} matches")
        return analysis
    
    def _summarize_logs(self, logs: str) -> str:
        """Summarize incident logs."""
        lines = logs.split('\n')
        error_lines = [
            line for line in lines
            if any(keyword in line.lower() for keyword in ['error', 'failed', 'exception', 'critical'])
        ]
        
        summary = f"Log size: {len(logs)} chars, {len(lines)} lines"
        if error_lines:
            summary += f", {len(error_lines)} error lines"
        
        return summary
    
    def _get_next_steps(self, matches: List[Tuple[IncidentTemplate, float]]) -> List[str]:
        """Generate next steps based on incident matches."""
        if not matches:
            return [
                "1. Collect more detailed logs",
                "2. Reach out to platform engineering",
                "3. Create incident ticket with detailed timeline"
            ]
        
        top_template = matches[0][0]
        return [
            f"1. {top_template.initial_questions[0]}",
            f"2. Execute: {top_template.resolution_steps[0]}",
            "3. If symptoms persist, escalate to on-call engineer"
        ]
