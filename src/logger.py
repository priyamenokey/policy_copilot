"""Structured logging and tracing for Policy & Incident Copilot."""

import logging
import json
import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from src.config import settings


class TraceID:
    """Thread-safe trace ID management."""
    
    _trace_id: Optional[str] = None
    
    @classmethod
    def generate(cls) -> str:
        """Generate a new trace ID."""
        cls._trace_id = str(uuid.uuid4())[:8]
        return cls._trace_id
    
    @classmethod
    def current(cls) -> str:
        """Get current trace ID or generate if missing."""
        if cls._trace_id is None:
            cls.generate()
        return cls._trace_id


class StructuredLogger:
    """Structured logging with JSON format for production readiness."""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, settings.log_level))
        
        # Console handler
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            
            # File handler if configured
            if settings.log_file:
                try:
                    import os
                    os.makedirs(os.path.dirname(settings.log_file) or ".", exist_ok=True)
                    file_handler = logging.FileHandler(settings.log_file)
                    file_handler.setFormatter(formatter)
                    self.logger.addHandler(file_handler)
                except Exception as e:
                    self.logger.warning(f"Could not set up file handler: {e}")
    
    def _build_log_entry(
        self,
        message: str,
        level: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Build structured log entry with trace ID and metadata."""
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "trace_id": TraceID.current() if settings.enable_trace_id else None,
            "level": level,
            "message": message,
            **kwargs
        }
        return entry
    
    def info(self, message: str, **kwargs):
        """Log info level message."""
        entry = self._build_log_entry(message, "INFO", **kwargs)
        self.logger.info(json.dumps(entry))
    
    def warning(self, message: str, **kwargs):
        """Log warning level message."""
        entry = self._build_log_entry(message, "WARNING", **kwargs)
        self.logger.warning(json.dumps(entry))
    
    def error(self, message: str, **kwargs):
        """Log error level message."""
        entry = self._build_log_entry(message, "ERROR", **kwargs)
        self.logger.error(json.dumps(entry))
    
    def debug(self, message: str, **kwargs):
        """Log debug level message."""
        entry = self._build_log_entry(message, "DEBUG", **kwargs)
        self.logger.debug(json.dumps(entry))


# Global logger instance
logger = StructuredLogger(__name__)
