"""FastAPI server for the Policy & Incident Copilot."""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import json
from src.copilot import get_copilot
from src.logger import logger, TraceID


app = FastAPI(
    title="Policy & Incident Copilot API",
    description="Internal assistant for policy questions and incident triage",
    version="1.0.0"
)


class PolicyQuestion(BaseModel):
    """Policy question request."""
    question: str
    override_mode: Optional[str] = None


class IncidentReport(BaseModel):
    """Incident report request."""
    logs: str
    override_mode: Optional[str] = "multi"


@app.on_event("startup")
async def startup():
    """Initialize on startup."""
    logger.info("Policy & Incident Copilot API starting up")
    copilot = get_copilot()
    health = copilot.health_check()
    logger.info(f"API ready - Status: {health['status']}")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    copilot = get_copilot()
    return copilot.health_check()


@app.post("/v1/policy-question")
async def ask_policy_question(request: PolicyQuestion):
    """
    Ask a policy question.
    
    - **question**: Your policy question
    - **override_mode**: Force 'single' or 'multi' mode (optional)
    """
    trace_id = TraceID.generate()
    logger.info(
        "Policy question received",
        question_length=len(request.question),
        override_mode=request.override_mode,
        trace_id=trace_id
    )
    
    try:
        copilot = get_copilot()
        result = copilot.process_user_input(
            request.question,
            override_mode=request.override_mode
        )
        return result
    except Exception as e:
        logger.error(f"Error processing policy question: {e}", trace_id=trace_id)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/v1/incident-report")
async def report_incident(request: IncidentReport):
    """
    Report an incident with logs or symptoms.
    
    - **logs**: Incident logs, error messages, or symptoms
    - **override_mode**: Force 'single' or 'multi' mode (default: multi)
    """
    trace_id = TraceID.generate()
    logger.info(
        "Incident report received",
        logs_length=len(request.logs),
        override_mode=request.override_mode,
        trace_id=trace_id
    )
    
    try:
        copilot = get_copilot()
        result = copilot.process_user_input(
            request.logs,
            override_mode=request.override_mode or "multi"
        )
        return result
    except Exception as e:
        logger.error(f"Error processing incident: {e}", trace_id=trace_id)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/v1/process")
async def process_request(request: dict):
    """
    Generic request processor - automatically routes to policy or incident.
    
    Request body:
    ```json
    {
      "input": "Your question or incident description",
      "type": "auto",  # 'policy', 'incident', or 'auto' for auto-detection
      "override_mode": "single"  # optional
    }
    ```
    """
    trace_id = TraceID.generate()
    
    try:
        input_text = request.get("input", "")
        req_type = request.get("type", "auto")
        override_mode = request.get("override_mode")
        
        if not input_text:
            raise HTTPException(status_code=400, detail="'input' field required")
        
        logger.info(
            "Generic request received",
            input_length=len(input_text),
            request_type=req_type,
            trace_id=trace_id
        )
        
        copilot = get_copilot()
        result = copilot.process_user_input(input_text, override_mode)
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing request: {e}", trace_id=trace_id)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/v1/policies")
async def list_policies():
    """List available policy categories and count."""
    try:
        from src.retrieval.repository import PolicyRetriever
        retriever = PolicyRetriever()
        categories = retriever.get_all_categories()
        return {
            "status": "success",
            "categories": categories,
            "total_categories": len(categories)
        }
    except Exception as e:
        logger.error(f"Error listing policies: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/v1/incidents/types")
async def list_incident_types():
    """List available incident triage templates."""
    try:
        from src.retrieval.repository import IncidentAnalyzer
        analyzer = IncidentAnalyzer()
        types = []
        for template in analyzer._templates.values():
            types.append({
                "id": template.id,
                "name": template.name,
                "severity": template.severity_level,
                "symptoms": template.symptoms[:3]  # First 3 symptoms
            })
        return {
            "status": "success",
            "incident_types": types,
            "total_types": len(types)
        }
    except Exception as e:
        logger.error(f"Error listing incident types: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions."""
    trace_id = TraceID.current()
    logger.warning(
        f"HTTP error {exc.status_code}",
        detail=exc.detail,
        trace_id=trace_id
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "trace_id": trace_id
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
