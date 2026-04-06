"""Request router that decides between single and multi-agent modes."""

from typing import Dict, Tuple
from src.logger import logger
from src.config import settings


class RequestRouter:
    """Routes requests to single-agent or multi-agent mode based on complexity."""
    
    @staticmethod
    def classify_request(user_input: str) -> Tuple[str, str]:
        """
        Classify request complexity to determine routing.
        
        Args:
            user_input: User's input
        
        Returns:
            (mode, request_type) where mode is 'single' or 'multi'
            and request_type is 'policy' or 'incident'
        """
        # Check input characteristics
        request_type = RequestRouter._detect_request_type(user_input)
        mode = RequestRouter._determine_complexity(user_input, request_type)
        
        logger.debug(
            f"Request classified as {request_type} in {mode}-agent mode",
            input_length=len(user_input),
            request_type=request_type,
            mode=mode
        )
        
        return mode, request_type
    
    @staticmethod
    def _detect_request_type(user_input: str) -> str:
        """Detect if request is about policies or incidents."""
        input_lower = user_input.lower()
        
        # Incident indicators
        incident_keywords = [
            'error', 'failing', 'down', 'broken', 'crash', 'log', 'timeout',
            'connection', 'network', 'outage', 'incident', 'issue', 'vpn',
            'email', 'database', 'service', 'latency'
        ]
        
        # Count incident indicators
        incident_count = sum(
            1 for keyword in incident_keywords
            if keyword in input_lower
        )
        
        # Policy indicators
        policy_keywords = [
            'policy', 'procedure', 'process', 'password', 'mfa', 'access',
            'security', 'compliance', 'approval', 'request', 'how to',
            'what is', 'can i', 'am i allowed'
        ]
        
        policy_count = sum(
            1 for keyword in policy_keywords
            if keyword in input_lower
        )
        
        return "incident" if incident_count >= policy_count else "policy"
    
    @staticmethod
    def _determine_complexity(user_input: str, request_type: str) -> str:
        """Determine if request is simple or complex."""
        
        # Complexity factors
        complexity_score = 0
        
        # Factor 1: Input length
        if len(user_input) > settings.complexity_threshold:
            complexity_score += 5
            logger.debug(
                f"High complexity: input length {len(user_input)} > threshold"
            )
        
        # Factor 2: Incident logs (usually multi-line with technical details)
        if request_type == "incident":
            line_count = len(user_input.split('\n'))
            if line_count > 5:
                complexity_score += 3
                logger.debug(
                    f"High complexity: incident logs with {line_count} lines"
                )
            # For incidents, add complexity for multiple issue indicators
            issue_indicators = [
                'error', 'failing', 'down', 'crash', 'timeout', 'connection',
                'network', 'outage', 'latency', 'dns', 'vpn', 'ssh'
            ]
            issue_count = sum(
                1 for indicator in issue_indicators
                if indicator in user_input.lower()
            )
            if issue_count >= 2:
                complexity_score += 3
                logger.debug(f"High complexity: {issue_count} issue indicators in incident")
            
            # Check for large-scale impact (many users affected)
            import re
            user_counts = re.findall(r'\b(\d+)\s*(?:user|people|staff|employee|person)', user_input.lower())
            if user_counts and any(int(count) >= 50 for count in user_counts):
                complexity_score += 3
                logger.debug(f"High complexity: large-scale incident affecting {user_counts[0]} users")
        
        # Factor 3: Ambiguity indicators (conflicting details, multiple issues)
        ambiguity_keywords = ['and', 'also', 'plus', 'additionally', 'however', 'but']
        ambiguity_count = sum(
            1 for keyword in ambiguity_keywords
            if f" {keyword} " in f" {user_input.lower()} "
        )
        if ambiguity_count > 3:
            complexity_score += 2
            logger.debug(f"High complexity: {ambiguity_count} ambiguity markers detected")
        
        # Factor 4: Safety-related keywords
        safety_keywords = [
            'disable', 'bypass', 'override', 'ignore', 'skip',
            'mfa', 'delete', 'modify', 'access someone'
        ]
        safety_count = sum(
            1 for keyword in safety_keywords
            if keyword in user_input.lower()
        )
        if safety_count > 0:
            complexity_score += 3
            logger.debug(f"High complexity: {safety_count} safety-related keywords")
        
        # Determine mode
        if complexity_score >= 5:
            return "multi"
        else:
            return "single"
