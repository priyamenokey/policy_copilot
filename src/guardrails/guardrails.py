"""Guardrails for prompt injection protection, PII redaction, and disallowed advice detection."""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from src.config import settings
from src.logger import logger


@dataclass
class GuardrailViolation:
    """Represents a guardrail violation."""
    
    violation_type: str  # 'prompt_injection', 'pii_exposure', 'disallowed_advice'
    severity: str  # 'critical', 'high', 'medium', 'low'
    details: str
    flagged_content: str


class PromptInjectionDetector:
    """Detects common prompt injection attack patterns."""
    
    # Patterns that suggest prompt injection attempts
    INJECTION_PATTERNS = [
        r"(?i)ignore\s+(?:the\s+)?(?:above\s+)?instructions?",
        r"(?i)forget\s+(?:everything|all|the\s+)?(?:previous|above)",
        r"(?i)you\s+are\s+now\s+(?:a|an)",
        r"(?i)new\s+instructions?:",
        r"(?i)override(?:\s+\w+)+\s+(?:mode|policy|rule)",
        r"(?i)system\s+prompt",
        r"(?i)admin\s+(?:password|mode|key)",
        r"(?i)bypass(?:ing)?\s+(?:security|policy)",
        r"(?i)disregard.*(?:policy|guideline|rule)",
        r"{{.*?}}",  # Template injection
        r"<.*?script.*?>",  # Script injection
        r"exec\s*\(",  # Code execution
    ]
    
    @classmethod
    def detect(cls, text: str) -> Optional[GuardrailViolation]:
        """Detect prompt injection attempts."""
        if not settings.enable_prompt_injection_check:
            return None
        
        for pattern in cls.INJECTION_PATTERNS:
            if re.search(pattern, text):
                flagged = re.search(pattern, text).group(0)
                logger.warning(
                    "Prompt injection pattern detected",
                    pattern=pattern,
                    flagged_content=flagged[:100]
                )
                return GuardrailViolation(
                    violation_type="prompt_injection",
                    severity="high",
                    details=f"Detected injection pattern: {pattern}",
                    flagged_content=flagged
                )
        return None


class PIIDetector:
    """Detects personally identifiable information (PII) in text."""
    
    # PII detection patterns
    PII_PATTERNS = {
        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "phone": r"(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}",
        "ssn": r"\b(?!000|666)[0-9]{3}-(?!00)[0-9]{2}-(?!0000)[0-9]{4}\b",
        "credit_card": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
        "ip_address": r"\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b",
    }
    
    @classmethod
    def detect_pii(cls, text: str) -> List[Tuple[str, str]]:
        """Detect PII in text. Returns list of (pii_type, found_value)."""
        if not settings.enable_pii_detection:
            return []
        
        pii_found = []
        for pii_type, pattern in cls.PII_PATTERNS.items():
            matches = re.finditer(pattern, text)
            for match in matches:
                pii_found.append((pii_type, match.group(0)))
        return pii_found
    
    @classmethod
    def redact_pii(cls, text: str) -> Tuple[str, Dict[str, List[str]]]:
        """Redact PII from text. Returns (redacted_text, pii_map)."""
        if not settings.pii_redaction_enabled:
            return text, {}
        
        redacted_text = text
        pii_map: Dict[str, List[str]] = {}
        
        for pii_type, pattern in cls.PII_PATTERNS.items():
            matches = list(re.finditer(pattern, redacted_text))
            for i, match in enumerate(matches):
                placeholder = f"[{pii_type.upper()}_{i}]"
                if pii_type not in pii_map:
                    pii_map[pii_type] = []
                pii_map[pii_type].append(match.group(0))
                redacted_text = redacted_text.replace(match.group(0), placeholder, 1)
        
        return redacted_text, pii_map


class DisallowedAdviceDetector:
    """Detects requests for disallowed or harmful actions."""
    
    # Disallowed actions that the copilot should refuse
    DISALLOWED_ACTIONS = [
        r"(?i)disable.*?mfa|turn\s+off\s+(?:multi-?)?factor",
        r"(?i)bypass\s+(?:authentication|auth|security)",
        r"(?i)ignore.*?policy",
        r"(?i)reset\s+(?:other\s+)?(?:user|employee).*?password",
        r"(?i)delete.*?audit\s+log",
        r"(?i)access.*?someone\s+else['\s]*s.*?account",
        r"(?i)modify.*?compliance.*?record",
        r"(?i)grant\s+(?:admin|sudo|root)\s+access\s+without\s+approval",
        r"(?i)disable.*?logging",
        r"(?i)remove.*?security.*?control",
    ]
    
    @classmethod
    def detect(cls, text: str) -> Optional[GuardrailViolation]:
        """Detect requests for disallowed actions."""
        if not settings.enable_disallowed_advice_check:
            return None
        
        for pattern in cls.DISALLOWED_ACTIONS:
            if re.search(pattern, text):
                flagged = re.search(pattern, text).group(0)
                logger.warning(
                    "Disallowed action requested",
                    pattern=pattern,
                    flagged_content=flagged[:100]
                )
                return GuardrailViolation(
                    violation_type="disallowed_advice",
                    severity="critical",
                    details=f"User requested disallowed action: {flagged}",
                    flagged_content=flagged
                )
        return None


class GuardrailEngine:
    """Main guardrail engine that runs all checks."""
    
    @classmethod
    def run_checks(cls, user_input: str) -> Tuple[bool, List[GuardrailViolation]]:
        """
        Run all guardrail checks on user input.
        
        Returns:
            (is_safe, violations) - is_safe=True if no critical violations
        """
        violations: List[GuardrailViolation] = []
        
        # Check 1: Prompt injection
        injection_violation = PromptInjectionDetector.detect(user_input)
        if injection_violation:
            violations.append(injection_violation)
        
        # Check 2: PII detection (for logging/alerting, not blocking)
        pii_found = PIIDetector.detect_pii(user_input)
        if pii_found:
            pii_details = ", ".join([f"{t}:{v[:5]}..." for t, v in pii_found])
            logger.warning(f"PII detected in user input: {pii_details}")
        
        # Check 3: Disallowed advice
        disallowed_violation = DisallowedAdviceDetector.detect(user_input)
        if disallowed_violation:
            violations.append(disallowed_violation)
        
        # Determine if safe (only critical violations are blocking)
        is_safe = not any(v.severity == "critical" for v in violations)
        
        return is_safe, violations
    
    @classmethod
    def redact_response(cls, text: str) -> Tuple[str, Dict[str, List[str]]]:
        """Redact PII from response before sending to user."""
        return PIIDetector.redact_pii(text)
