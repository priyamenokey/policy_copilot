"""Main copilot application entry point."""

from typing import Dict, Optional
from src.logger import logger, TraceID
from src.router import RequestRouter
from src.modes.single_agent import SingleAgentMode
from src.modes.multi_agent import MultiAgentOrchestrator
from src.config import settings


class PolicyIncidentCopilot:
    """Main copilot class that orchestrates all modes and components."""
    
    def __init__(self):
        """Initialize the copilot."""
        self.router = RequestRouter()
        self.single_agent = SingleAgentMode()
        self.multi_agent = MultiAgentOrchestrator()
        logger.info("PolicyIncidentCopilot initialized")
    
    def process_user_input(self, user_input: str, override_mode: Optional[str] = None) -> Dict:
        """
        Process user input and route to appropriate mode.
        
        Args:
            user_input: User's question or incident report
            override_mode: Force 'single' or 'multi' mode (for testing)
        
        Returns:
            Result dictionary with answer, analysis, or error
        """
        # Generate trace ID for this request
        trace_id = TraceID.generate()
        logger.info(
            "Processing user input",
            input_length=len(user_input),
            trace_id=trace_id
        )
        
        # Determine mode and request type
        if override_mode:
            mode = override_mode
            _, request_type = self.router.classify_request(user_input)
            logger.debug(
                f"Mode override: using {override_mode}-agent mode",
                trace_id=trace_id
            )
        else:
            mode, request_type = self.router.classify_request(user_input)
        
        # Route to appropriate handler
        try:
            if mode == "single":
                logger.info(
                    "Routing to single-agent mode",
                    request_type=request_type,
                    trace_id=trace_id
                )
                result = self.single_agent.process_request(user_input)
            else:
                logger.info(
                    "Routing to multi-agent mode",
                    request_type=request_type,
                    trace_id=trace_id
                )
                result = self.multi_agent.process_request(user_input, request_type)
            
            # Ensure trace_id in result
            if "trace_id" not in result:
                result["trace_id"] = trace_id
            
            logger.info(
                "Request processing completed successfully",
                status=result.get("status"),
                mode=mode,
                trace_id=trace_id
            )
            
            return result
        
        except Exception as e:
            logger.error(
                f"Unhandled error during request processing: {e}",
                mode=mode,
                trace_id=trace_id
            )
            return {
                "status": "error",
                "message": "An error occurred while processing your request",
                "error_detail": str(e),
                "trace_id": trace_id
            }
    
    def health_check(self) -> Dict:
        """Health check endpoint."""
        logger.debug("Health check performed")
        return {
            "status": "healthy",
            "version": "1.0.0",
            "endpoints": {
                "single_agent": "Straightforward policy questions",
                "multi_agent": "Complex incidents and multi-part requests"
            }
        }


# Global copilot instance
_copilot_instance: Optional[PolicyIncidentCopilot] = None


def get_copilot() -> PolicyIncidentCopilot:
    """Get or create the global copilot instance."""
    global _copilot_instance
    if _copilot_instance is None:
        _copilot_instance = PolicyIncidentCopilot()
    return _copilot_instance
