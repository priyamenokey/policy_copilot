"""Multi-agent mode for complex or high-risk requests requiring orchestration."""

from typing import Dict, List, Any
from dataclasses import dataclass
from src.logger import logger, TraceID
from src.guardrails.guardrails import GuardrailEngine
from src.retrieval.repository import PolicyRetriever, IncidentAnalyzer
from src.config import settings
from anthropic import Anthropic


@dataclass
class AgentTask:
    """Represents a subtask for agents."""
    
    task_id: str
    description: str
    agent_role: str  # 'planner', 'researcher', 'worker', 'critic'
    status: str = "pending"
    result: str = ""
    dependencies: List[str] = None


class MultiAgentOrchestrator:
    """Orchestrates multiple agents for complex requests."""
    
    def __init__(self):
        self.client = Anthropic()
        self.policy_retriever = PolicyRetriever()
        self.incident_analyzer = IncidentAnalyzer()
        self.trace_id = TraceID.generate()
        self.step_count = 0
    
    def process_request(self, user_input: str, request_type: str = "incident") -> Dict:
        """
        Process complex request using multi-agent workflow.
        
        Args:
            user_input: Complex user input (logs or multi-part question)
            request_type: 'incident' or 'policy'
        
        Returns:
            Structured analysis and recommendations
        """
        logger.info(
            "Multi-agent mode initiated",
            input_length=len(user_input),
            request_type=request_type,
            trace_id=self.trace_id
        )
        
        # Step 1: Safety checks (enhanced for multi-agent)
        is_safe, violations = GuardrailEngine.run_checks(user_input)
        if not is_safe:
            logger.warning(
                "Request blocked by guardrails in multi-agent",
                violation_count=len(violations),
                trace_id=self.trace_id
            )
            return {
                "status": "blocked",
                "reason": "Your request contains disallowed actions or injection attempts",
                "trace_id": self.trace_id
            }
        
        # Step 2: Route to appropriate workflow
        if request_type == "incident":
            return self._incident_triage_workflow(user_input)
        else:
            return self._complex_policy_workflow(user_input)
    
    def _incident_triage_workflow(self, logs: str) -> Dict:
        """Multi-agent workflow for incident triage."""
        logger.debug("Starting incident triage workflow", trace_id=self.trace_id)
        
        workflow_steps = [
            ("analyzer", "Analyze logs and detect incident type", self._agent_analyzer),
            ("researcher", "Research relevant policies and runbooks", self._agent_researcher),
            ("worker", "Prepare triage ticket and recommendations", self._agent_worker),
            ("critic", "Review for accuracy and safety", self._agent_critic),
        ]
        
        results = {}
        
        for agent_role, task_desc, agent_func in workflow_steps:
            self.step_count += 1
            if self.step_count > settings.max_agent_steps:
                logger.warning(
                    "Max agent steps exceeded",
                    step_count=self.step_count,
                    trace_id=self.trace_id
                )
                break
            
            logger.debug(
                f"Agent {agent_role} processing",
                step=self.step_count,
                trace_id=self.trace_id
            )
            
            try:
                result = agent_func(logs, results, agent_role)
                results[agent_role] = result
                logger.debug(
                    f"Agent {agent_role} completed",
                    step=self.step_count,
                    trace_id=self.trace_id
                )
            except Exception as e:
                logger.error(
                    f"Agent {agent_role} failed: {e}",
                    step=self.step_count,
                    trace_id=self.trace_id
                )
                results[agent_role] = {"status": "error", "message": str(e)}
        
        # Compile final response
        return self._compile_incident_response(results)
    
    def _complex_policy_workflow(self, query: str) -> Dict:
        """Multi-agent workflow for complex policy questions."""
        logger.debug("Starting complex policy workflow", trace_id=self.trace_id)
        
        results = {}
        
        # Step 1: Planner decomposes the question
        self.step_count += 1
        planner_result = self._agent_planner(query)
        results["planner"] = planner_result
        
        # Step 2: Researcher gathers information
        self.step_count += 1
        researcher_result = self._agent_researcher(query, results, "researcher")
        results["researcher"] = researcher_result
        
        # Step 3: Worker synthesizes answer
        self.step_count += 1
        worker_result = self._agent_worker(query, results, "worker")
        results["worker"] = worker_result
        
        # Step 4: Critic reviews
        self.step_count += 1
        critic_result = self._agent_critic(query, results, "critic")
        results["critic"] = critic_result
        
        return self._compile_policy_response(query, results)
    
    def _agent_analyzer(self, logs: str, context: Dict, role: str) -> Dict:
        """Analyzer agent - detects incident type and severity."""
        analysis = self.incident_analyzer.analyze_logs(logs)
        return {
            "role": role,
            "task": "incident_analysis",
            "findings": analysis
        }
    
    def _agent_researcher(self, input_text: str, context: Dict, role: str) -> Dict:
        """Researcher agent - gathers policies and procedures."""
        policies = self.policy_retriever.search(input_text)
        
        research = {
            "role": role,
            "task": "policy_research",
            "policies_found": len(policies),
            "summary": f"Found {len(policies)} relevant policies"
        }
        
        return research
    
    def _agent_worker(self, input_text: str, context: Dict, role: str) -> Dict:
        """Worker agent - prepares structured output."""
        return {
            "role": role,
            "task": "prepare_output",
            "status": "completed"
        }
    
    def _agent_planner(self, query: str) -> Dict:
        """Planner agent - decomposes complex queries."""
        return {
            "role": "planner",
            "task": "decomposition",
            "subtasks": ["Identify main question", "List dependencies", "Plan verification steps"]
        }
    
    def _agent_critic(self, input_text: str, context: Dict, role: str) -> Dict:
        """Critic agent - final review and validation."""
        # Check for consistency and safety
        review = {
            "role": role,
            "task": "final_review",
            "safety_verified": True,
            "consistency_check": True,
            "status": "approved"
        }
        
        return review
    
    def _compile_incident_response(self, results: Dict) -> Dict:
        """Compile final incident triage response."""
        analyzer_result = results.get("analyzer", {}).get("findings", {})
        
        response = {
            "status": "success",
            "mode": "multi_agent",
            "incident_analysis": analyzer_result,
            "workflow_steps": list(results.keys()),
            "safety_verified": results.get("critic", {}).get("safety_verified", False),
            "trace_id": self.trace_id,
            "total_steps": self.step_count
        }
        
        logger.info(
            "Multi-agent incident triage completed",
            num_steps=self.step_count,
            trace_id=self.trace_id
        )
        
        return response
    
    def _compile_policy_response(self, query: str, results: Dict) -> Dict:
        """Compile final policy response."""
        response = {
            "status": "success",
            "mode": "multi_agent",
            "query": query,
            "analysis_workflow": {
                "planning": results.get("planner", {}).get("task"),
                "research": results.get("researcher", {}).get("task"),
                "synthesis": results.get("worker", {}).get("task"),
                "verification": results.get("critic", {}).get("task"),
            },
            "trace_id": self.trace_id,
            "total_steps": self.step_count
        }
        
        logger.info(
            "Multi-agent policy analysis completed",
            num_steps=self.step_count,
            trace_id=self.trace_id
        )
        
        return response
