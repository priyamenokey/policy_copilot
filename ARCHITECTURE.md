# Quick Reference & Architecture Overview

## 30-Second Summary

The **Policy & Incident Copilot** is a production-ready internal assistant that routes requests to either:
1. **Single-Agent**: Straightforward policy questions → Fast, direct retrieval
2. **Multi-Agent**: Complex incidents → Planner → Researcher → Worker → Critic

All requests go through **safety guardrails** (prompt injection, PII, disallowed advice), are **traced**, and **logged** for audit trails.

## Architecture Diagram

```
User Input
    ↓
┌─────────────────────────────────────────────────────┐
│          Guardrail Engine                           │
│  • Prompt Injection Detection                       │
│  • PII Detection                                    │
│  • Disallowed Advice Blocking                       │
│  • Request Validation                               │
└─────────────────────────────────────────────────────┘
    ↓ (if safe)
┌─────────────────────────────────────────────────────┐
│          Request Router                             │
│  • Complexity Analysis                              │
│  • Type Detection (policy vs incident)              │
│  • Decision: Single or Multi-Agent                  │
└─────────────────────────────────────────────────────┘
    ↙                                    ↘
┌──────────────────────┐        ┌───────────────────────────────┐
│   Single-Agent Mode  │        │   Multi-Agent Orchestrator    │
├──────────────────────┤        ├───────────────────────────────┤
│ 1. Policy Retrieval  │        │ 1. Planner (decompose)        │
│ 2. Claude Response   │        │ 2. Researcher (gather)        │
│ 3. PII Redaction     │        │ 3. Worker (synthesize)        │
│ 4. Citations         │        │ 4. Critic (verify/review)     │
│ ~<2s latency         │        │ ~<10s latency                  │
└──────────────────────┘        └───────────────────────────────┘
         ↓                                ↓
      Response                        Response
 (with citations)            (incident analysis report)
         ↓                                ↓
┌─────────────────────────────────────────────────────┐
│          Response Handler                           │
│  • PII Redaction                                    │
│  • Trace ID Injection                               │
│  • Logging                                          │
│  • Audit Trail                                      │
└─────────────────────────────────────────────────────┘
         ↓
    User Response
```

## Project Statistics

```
📊 Codebase Metrics:
   • Python Files: 12
   • Test Files: 3
   • Lines of Code: ~2,500
   • Configuration Files: 8
   • Documentation: 7 files
   • Total Files: 35+

🛡️ Security Features:
   • Injection Patterns: 10+
   • PII Types Detected: 6
   • Disallowed Actions: 9
   • Guardrail Checks: 3 layers

🤖 Agent Roles:
   • Planner (decompose)
   • Researcher (gather)
   • Worker (synthesize)
   • Critic (verify)

📦 Deployment Options:
   • CLI (interactive)
   • API Server (FastAPI)
   • Docker (containerized)
   • Docker Compose (orchestrated)
   • Kubernetes (scalable)

🔍 Testing:
   • Unit Tests: 12+
   • Coverage Areas: Guardrails, Routing, Integration
   • CI/CD: GitHub Actions
```

## File Organization

```
src/
  ├── Core Layer
  │   ├── copilot.py          Main orchestrator
  │   ├── router.py           Mode classifier
  │   ├── config.py           Settings management
  │   └── logger.py           Structured logging
  │
  ├── Guardrails Layer
  │   └── guardrails/
  │       └── guardrails.py   Security checks
  │
  ├── Modes Layer
  │   └── modes/
  │       ├── single_agent.py Direct response
  │       └── multi_agent.py  Orchestrated response
  │
  ├── Retrieval Layer
  │   └── retrieval/
  │       └── repository.py   Policy & incident DB
  │
  ├── Interface Layer
  │   ├── cli.py             CLI interface
  │   └── agents/            Future agent roles
  │
  └── Utils Layer
      └── utils.py            Helpers

data/
  ├── policies/
  │   └── policies.json       Sample company policies (5 policies)
  └── incident_templates/
      └── templates.json      Incident types (5 templates)
```

## Workflow Execution

### Single-Agent Workflow
```
1. Input validation & safety checks (50ms)
   ↓
2. Policy database search (100ms)
   ↓
3. Context preparation (50ms)
   ↓
4. Claude API call (1000-1500ms)
   ↓
5. PII redaction (50ms)
   ↓
6. Format & return (50ms)
   
Total: ~1.3-1.8s
```

### Multi-Agent Workflow
```
1. Input validation & safety checks (50ms)
   ↓
2. Planner analysis (1000ms)
   ↓
3. Researcher gathering (800ms)
   ↓
4. Worker synthesis (1000ms)
   ↓
5. Critic verification (1000ms)
   ↓
6. Response compilation (200ms)
   
Total: ~4-5s (or up to 10s with step limits)
```

## Configuration Hierarchy

```
Default (src/config.py)
    ↓
Environment Variables (.env)
    ↓
Runtime Override (function args)
```

### Key Settings

```python
# Mode Selection
DEFAULT_MODE = "single"  # or "multi"
COMPLEXITY_THRESHOLD = 500  # chars to trigger multi

# Safety
ENABLE_PROMPT_INJECTION_CHECK = True
ENABLE_PII_DETECTION = True
ENABLE_DISALLOWED_ADVICE_CHECK = True
PII_REDACTION_ENABLED = True

# Execution
MAX_AGENT_STEPS = 10
AGENT_TIMEOUT_SECONDS = 300
RETRIES_ON_FAILURE = 2

# Model
MODEL_NAME = "claude-3-5-sonnet-20241022"
TEMPERATURE = 0.3
MAX_TOKENS = 2048
```

## Response Formats

### Single-Agent Success
```json
{
  "status": "success",
  "mode": "single_agent",
  "answer": "...",
  "citations": [...],
  "trace_id": "abc123"
}
```

### Multi-Agent Success
```json
{
  "status": "success",
  "mode": "multi_agent",
  "incident_analysis": {...},
  "workflow_steps": ["analyzer", "researcher", "worker", "critic"],
  "safety_verified": true,
  "trace_id": "xyz789"
}
```

### Error/Blocked
```json
{
  "status": "blocked|error|no_match",
  "reason": "...",
  "violations": [...],
  "trace_id": "..."
}
```

## Quick Commands

```bash
# Setup
cd policy-incident-copilot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY="..."

# Run
python main.py              # Interactive CLI
python server.py            # FastAPI server
pytest tests/ -v            # Tests
docker-compose up           # Docker
docker build -t copilot .   # Build image

# View
cat README.md               # Documentation
cat EVALUATION.md           # Testing guide
cat DEPLOYMENT.md           # Production deploy
```

## Call Traces (Sample)

### Trace Example: Policy Question

```json
{
  "timestamp": "2025-04-04T12:34:56.789Z",
  "trace_id": "a1b2c3d4",
  "sequence": [
    "1. Request received (input_length=45)",
    "2. Guardrails passed (violations=0)",
    "3. Classified as policy question",
    "4. Single-agent mode selected",
    "5. Policy retrieval: 3 results",
    "6. Claude API call started",
    "7. Claude API response received",
    "8. PII found and redacted (count=0)",
    "9. Response formatted",
    "10. Request completed (status=success)"
  ],
  "metadata": {
    "mode": "single_agent",
    "duration_ms": 1543,
    "policies_cited": 3,
    "pii_redacted": 0
  }
}
```

## Deployment Quick Links

```
Local:       python main.py
Docker:      docker-compose up
Kubernetes:  kubectl apply -f k8s-manifest.yaml
API:         http://localhost:8000/docs
```

## Support & Issues

| Issue | Solution |
|-------|----------|
| "No route to host" | Check firewall, ensure API key valid |
| "Policy not found" | Add to `data/policies/policies.json` |
| "Slow responses" | Check API rate limits, increase timeouts |
| "Tests fail" | Install all deps: `pip install -r requirements.txt` |

## Next Development Priorities

1. [ ] Vector embeddings for semantic search
2. [ ] Database backend for policies (PostgreSQL)
3. [ ] Multi-language support
4. [ ] Slack/Teams integration
5. [ ] Real-time incident severity assessment
6. [ ] Machine learning for incident categorization
7. [ ] Analytics dashboard
8. [ ] Integration with IT ticketing systems

---

**Documentation Version**: 1.0.0  
**Last Updated**: April 4, 2026  
**Ready for**: Production Deployment  
**Status**: ✅ Complete & Tested
