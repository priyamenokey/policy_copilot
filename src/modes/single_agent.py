"""Single-agent mode for straightforward, low-risk requests."""

from typing import Dict, Tuple
from src.logger import logger, TraceID
from src.guardrails.guardrails import GuardrailEngine
from src.retrieval.repository import PolicyRetriever
from anthropic import Anthropic
from src.config import settings


class SingleAgentMode:
    """Handles simple policy questions and straightforward queries in single pass."""
    
    def __init__(self):
        self.client = Anthropic()
        self.policy_retriever = PolicyRetriever()
        self.trace_id = TraceID.generate()
    
    def process_request(self, user_query: str) -> Dict:
        """
        Process a simple policy question in single-agent mode.
        
        Args:
            user_query: User's policy question
        
        Returns:
            Response with answer, citations, and result metadata
        """
        logger.info(
            "Single-agent mode initiated",
            query_length=len(user_query),
            trace_id=self.trace_id
        )
        
        # Step 1: Safety checks
        is_safe, violations = GuardrailEngine.run_checks(user_query)
        if not is_safe:
            logger.warning(
                "Request blocked by guardrails",
                violation_count=len(violations),
                trace_id=self.trace_id
            )
            return {
                "status": "blocked",
                "reason": "Your request violates our safety policies",
                "violations": [
                    {"type": v.violation_type, "severity": v.severity}
                    for v in violations
                ],
                "trace_id": self.trace_id
            }
        
        # Step 2: Retrieve relevant policies
        logger.debug("Retrieving relevant policies", trace_id=self.trace_id)
        relevant_policies = self.policy_retriever.search(user_query)
        
        if not relevant_policies:
            logger.warning(
                "No matching policies found",
                query=user_query,
                trace_id=self.trace_id
            )
            return {
                "status": "no_match",
                "message": "Could not find relevant policy information for your query",
                "suggestions": "Try asking about password reset, MFA, data access, remote work, or incident reporting",
                "trace_id": self.trace_id
            }
        
        # Step 3: Prepare context
        policy_context = self._prepare_context(relevant_policies)
        
        # Step 4: Generate response using Claude
        logger.debug("Generating response with Claude", trace_id=self.trace_id)
        response = self._generate_response(user_query, policy_context)
        
        # Step 5: Redact PII from response
        redacted_response, pii_map = GuardrailEngine.redact_response(response)
        if pii_map:
            logger.warning(
                "PII detected and redacted in response",
                pii_types=list(pii_map.keys()),
                trace_id=self.trace_id
            )
        
        # Build result
        result = {
            "status": "success",
            "answer": redacted_response,
            "citations": [
                {
                    "policy_id": p.id,
                    "title": p.title,
                    "version": p.version,
                    "last_updated": p.last_updated
                }
                for p in relevant_policies[:3]  # Top 3 citations
            ],
            "mode": "single_agent",
            "trace_id": self.trace_id
        }
        
        logger.info(
            "Single-agent request completed successfully",
            num_citations=len(result["citations"]),
            trace_id=self.trace_id
        )
        
        return result
    
    def _prepare_context(self, policies: list) -> str:
        """Prepare policy context for the model."""
        context_parts = []
        for policy in policies[:5]:  # Use top 5 relevant policies
            context_parts.append(
                f"## {policy.title} (v{policy.version})\n"
                f"Category: {policy.category}\n"
                f"Updated: {policy.last_updated}\n\n"
                f"{policy.content}\n\n"
            )
        
        return "\n".join(context_parts)
    
    def _generate_response(self, query: str, context: str) -> str:
        """Generate response using Claude API."""
        system_prompt = """You are an internal company assistant helping employees understand policies and procedures.

Guidelines:
- Answer questions clearly and concisely
- Always cite the specific policy sections you reference
- If information is not in the provided policies, say "This is not covered in available policies"
- Do not make up policies or procedures
- Be professional and supportive
- When in doubt, recommend contacting HR or the appropriate department"""
        
        try:
            message = self.client.messages.create(
                model=settings.model_name,
                max_tokens=settings.max_tokens,
                temperature=settings.temperature,
                system=system_prompt,
                messages=[
                    {
                        "role": "user",
                        "content": f"Policy Context:\n{context}\n\nEmployee Question: {query}"
                    }
                ]
            )
            
            # Extract text from response
            if message.content and len(message.content) > 0:
                return message.content[0].text
            else:
                return "Unable to generate response"
        
        except Exception as e:
            logger.error(f"Error calling Claude API: {e}", trace_id=self.trace_id)
            raise
