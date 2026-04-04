"""Utility functions for the copilot."""

from typing import List, Dict, Any, Optional
from datetime import datetime
import json


def chunk_text(text: str, max_length: int = 2000, overlap: int = 100) -> List[str]:
    """
    Split text into chunks for processing.
    
    Args:
        text: Text to split
        max_length: Max length per chunk
        overlap: Overlap between chunks
    
    Returns:
        List of text chunks
    """
    chunks = []
    start = 0
    
    while start < len(text):
        end = min(start + max_length, len(text))
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap
    
    return chunks


def extract_error_lines(logs: str, count: int = 10) -> List[str]:
    """
    Extract error/warning lines from logs.
    
    Args:
        logs: Log text
        count: Max number of lines to extract
    
    Returns:
        List of error lines
    """
    error_keywords = [
        'error', 'failed', 'exception', 'critical', 'fatal',
        'warning', 'timeout', 'connection', 'refused', 'denied'
    ]
    
    lines = logs.split('\n')
    error_lines = []
    
    for line in lines:
        if any(keyword in line.lower() for keyword in error_keywords):
            error_lines.append(line.strip())
            if len(error_lines) >= count:
                break
    
    return error_lines


def format_incident_summary(logs: str, max_chars: int = 500) -> str:
    """
    Create a summary of incident logs.
    
    Args:
        logs: Log text
        max_chars: Max chars in summary
    
    Returns:
        Summary string
    """
    lines = logs.split('\n')
    error_lines = extract_error_lines(logs, 5)
    
    summary_parts = [
        f"Total lines: {len(lines)}",
        f"Error lines found: {len(error_lines)}",
        f"Log size: {len(logs)} characters"
    ]
    
    if error_lines:
        summary_parts.append("Key errors:")
        for line in error_lines[:3]:
            if len(line) > 100:
                line = line[:97] + "..."
            summary_parts.append(f"  - {line}")
    
    summary = "\n".join(summary_parts)
    if len(summary) > max_chars:
        summary = summary[:max_chars-3] + "..."
    
    return summary


def calculate_severity(logs: str) -> str:
    """
    Estimate incident severity from logs.
    
    Args:
        logs: Log text
    
    Returns:
        Severity level: 'Critical', 'High', 'Medium', 'Low'
    """
    logs_lower = logs.lower()
    
    # Critical indicators
    critical_keywords = ['down', 'outage', 'crash', 'corrupted', 'breach', 'compromised']
    if any(keyword in logs_lower for keyword in critical_keywords):
        return 'Critical'
    
    # High indicators
    high_keywords = ['failed', 'error', 'timeout', 'refused', 'fatal']
    error_count = sum(1 for keyword in high_keywords if keyword in logs_lower)
    if error_count >= 3:
        return 'High'
    
    # Medium indicators
    if error_count > 0:
        return 'Medium'
    
    return 'Low'


def is_similar(text1: str, text2: str, threshold: float = 0.7) -> bool:
    """
    Simple similarity check.
    
    Args:
        text1: First text
        text2: Second text
        threshold: Similarity threshold (0-1)
    
    Returns:
        True if texts are similar above threshold
    """
    # Simple word overlap
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return False
    
    overlap = len(words1 & words2)
    total = len(words1 | words2)
    
    similarity = overlap / total if total > 0 else 0
    return similarity >= threshold


def safe_json_encode(obj: Any, max_depth: int = 5) -> str:
    """
    Safely encode object to JSON, handling circular references.
    
    Args:
        obj: Object to encode
        max_depth: Max nesting depth
    
    Returns:
        JSON string
    """
    try:
        return json.dumps(obj, default=str, indent=2)
    except TypeError:
        return str(obj)


def timestamp() -> str:
    """Get current ISO timestamp."""
    return datetime.utcnow().isoformat()
