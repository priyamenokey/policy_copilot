# Policy & Incident Copilot

An internal assistant that helps employees answer policy/procedure questions and perform first-pass incident triage from user-reported symptoms and pasted logs.

## Features

### 🎯 Single-Agent Mode
- **Criteria**: Clear, low-risk questions about policies and procedures
- **Examples**: 
  - "What is the current password reset process?"
  - "How do I enable MFA?"
  - "What is the data access policy?"
- **Operation**: Single-pass retrieval and response with minimal latency
- **Output**: Concise answer with policy citations

### 🔀 Multi-Agent Mode  
- **Criteria**: Complex requests, long/technical incident logs, safety-sensitive queries
- **Examples**:
  - "VPN failing for 200 users, connection timeout errors..."
  - Multiple conflicting symptoms
  - Requests involving disallowed actions
- **Workflow**: 
  1. **Planner**: Decomposes complex queries into subtasks
  2. **Researcher**: Gathers policies, runbooks, incident templates
  3. **Worker**: Prepares structured triage ticket and recommendations
  4. **Critic**: Final verification, safety & consistency checks
- **Output**: Structured incident analysis with trace ID

## Safety & Guardrails

### 🛡️ Prompt Injection Protection
- Detects common injection patterns (ignore instructions, override, new instructions, etc.)
- Template injection detection ({{...}}, <script>)
- Code execution attempts detection

### 🔐 PII Detection & Redaction
- Email addresses, phone numbers, SSN, credit cards, IP addresses
- Automatic redaction before user response
- Logging of PII detection for audit trail

### ⛔ Disallowed Advice Detector
- Refuses requests to disable MFA, bypass auth, modify compliance records
- Detects requests to access other users' accounts
- Refuses privilege escalation without approval

### 📊 Production Readiness
- **Trace IDs**: All requests tracked with unique identifiers
- **Structured Logging**: JSON format with context for audit trails
- **Step Limits**: Max 10 agent steps to prevent runaway execution
- **Retries**: Configurable retry logic for resilience
- **Timeouts**: 300-second timeout per agent workflow

## Architecture

```
src/
├── copilot.py              # Main entrypoint
├── router.py               # Single vs multi-agent routing
├── config.py               # Configuration management
├── logger.py               # Structured logging with trace IDs
│
├── modes/
│   ├── single_agent.py     # Single-agent implementation
│   └── multi_agent.py      # Multi-agent orchestrator
│
├── guardrails/
│   └── guardrails.py       # Safety checks & PII handling
│
├── retrieval/
│   └── repository.py       # Policy & incident DB access
│
└── cli.py                  # Interactive CLI interface

data/
├── policies/
│   └── policies.json       # Policy documents database
└── incident_templates/
    └── templates.json      # Incident triage templates
```

## Installation

### Prerequisites
- Python 3.8+
- Anthropic API key

### Setup

1. **Clone the repository**
```bash
cd /Users/priyaravindran/Eval/policy-incident-copilot
```

2. **Create virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set environment variables**
```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

Or create a `.env` file:
```
ANTHROPIC_API_KEY=your-api-key-here
LOG_LEVEL=INFO
DEFAULT_MODE=single
```

## Usage

### Interactive CLI

```bash
python main.py
```

Commands:
- `q` - Ask a policy question
- `i` - Report an incident  
- `health` - Check copilot health
- `exit` - Exit

**Examples:**

```
Enter command: q
💬 Enter your policy question:
> How do I reset my password?

🤖 Processing...
✅ Answer:
To reset your password...
[Citations and details follow]
```

### Programmatic Usage

```python
from src.copilot import get_copilot

copilot = get_copilot()

# Simple policy question
result = copilot.process_user_input("What is the MFA policy?")

# Incident with automatic multi-agent routing
result = copilot.process_user_input("VPN failing for 200 users, timeout errors...")

# Force specific mode (for testing)
result = copilot.process_user_input(
    "Complex incident...",
    override_mode="multi"
)

print(f"Status: {result['status']}")
print(f"Trace ID: {result['trace_id']}")
```

## Response Format

### Single-Agent Success
```json
{
  "status": "success",
  "answer": "Policy answer with relevant details...",
  "citations": [
    {
      "policy_id": "pol-001",
      "title": "Password Reset and Management Policy",
      "version": "1.2",
      "last_updated": "2025-10-15"
    }
  ],
  "mode": "single_agent",
  "trace_id": "a1b2c3d4"
}
```

### Multi-Agent Incident Analysis
```json
{
  "status": "success",
  "mode": "multi_agent",
  "incident_analysis": {
    "timestamp": "2025-04-04T...",
    "log_summary": "Log size: 5000 chars, 150 lines, 42 error lines",
    "suspected_incident_types": [
      {
        "id": "inc-001",
        "name": "VPN Connectivity Issue",
        "severity": "High",
        "confidence": "95.0%",
        "initial_questions": [...],
        "suggested_actions": [...]
      }
    ],
    "next_steps": [...]
  },
  "workflow_steps": ["analyzer", "researcher", "worker", "critic"],
  "safety_verified": true,
  "trace_id": "x1y2z3w4",
  "total_steps": 4
}
```

### Blocked Request
```json
{
  "status": "blocked",
  "reason": "Your request violates our safety policies",
  "violations": [
    {
      "type": "disallowed_advice",
      "severity": "critical"
    }
  ],
  "trace_id": "a1b2c3d4"
}
```

## Testing

Run the test suite:

```bash
# All tests
pytest tests/ -v

# Guardrails tests
pytest tests/test_guardrails.py -v

# Router tests
pytest tests/test_router.py -v

# Integration tests
pytest tests/test_copilot.py -v
```

## Configuration

Edit `src/config.py` or set environment variables:

| Setting | Default | Description |
|---------|---------|-------------|
| `COMPLEXITY_THRESHOLD` | 500 | Character count to trigger multi-agent |
| `MAX_AGENT_STEPS` | 10 | Max steps before timeout |
| `AGENT_TIMEOUT_SECONDS` | 300 | Timeout per workflow |
| `MODEL_NAME` | claude-3-5-sonnet-20241022 | Claude model version |
| `TEMPERATURE` | 0.3 | Response creativity (0-1) |
| `MAX_TOKENS` | 2048 | Max response length |
| `ENABLE_PROMPT_INJECTION_CHECK` | true | Prompt injection detection |
| `ENABLE_PII_DETECTION` | true | PII detection in logs |
| `ENABLE_DISALLOWED_ADVICE_CHECK` | true | Safety guardrails |
| `PII_REDACTION_ENABLED` | true | Redact PII from responses |

## Logging & Tracing

Structured logging with trace IDs for all requests:

```
{
  "timestamp": "2025-04-04T12:34:56.789...",
  "trace_id": "a1b2c3d4",
  "level": "INFO",
  "message": "Single-agent request completed successfully",
  "num_citations": 3,
  ...
}
```

View logs:
```bash
tail -f logs/copilot.log | grep "trace_id"
```

## Production Deployment

### Before deploying to production:

1. **Update policies database** (`data/policies/policies.json`)
2. **Add incident templates** specific to your systems
3. **Configure settings** in `.env` for production
4. **Enable PII redaction** for compliance
5. **Set up secure credential storage** for API keys
6. **Configure logging and monitoring**
7. **Run security tests** on guardrails
8. **Set up alerting** for blocked requests and errors

### Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
ENV PYTHONUNBUFFERED=1
CMD ["python", "main.py"]
```

Build and run:
```bash
docker build -t policy-copilot .
docker run -e ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY policy-copilot
```

## Security Considerations

- ✅ All requests validated against guardrails before processing
- ✅ PII detected and redacted from responses
- ✅ Prompt injection patterns blocked
- ✅ Disallowed actions refused with tracing
- ✅ Audit trail for all interactions (trace IDs)
- ✅ Model operates in "assistant" role, not admin
- ⚠️ Policies should be stored safely and version-controlled
- ⚠️ Regularly audit blocked requests and guardrail violations
- ⚠️ Keep API keys in secure environment variables only

## Troubleshooting

### "No matching policies found"
- Check policy database at `data/policies/policies.json`
- Verify policy keywords match the question
- Use more specific search terms

### "Max agent steps exceeded"
- Complex query decomposed into too many subtasks
- Increase `MAX_AGENT_STEPS` in config if needed
- Report to team if pattern occurs

### "Request blocked by guardrails"
- Check the violation type (injection, PII, disallowed)
- Rephrase or contact administrator if legitimate
- Review logs for audit trail

### API Rate Limits
- Check Anthropic API usage
- Implement request queuing for high volume
- Use models with higher rate limits

## Future Enhancements

- [ ] Vector embeddings for semantic policy/incident matching
- [ ] Custom policies per department
- [ ] Real-time incident severity assessment  
- [ ] Integration with ticketing system (JIRA, ServiceNow)
- [ ] Machine learning-based incident categorization
- [ ] Multi-language support
- [ ] Slack/Teams bot integration

## Contributing

1. Create feature branch: `git checkout -b feature/my-feature`
2. Make changes and test: `pytest tests/`
3. Commit: `git commit -am "Add feature"`
4. Push: `git push origin feature/my-feature`
5. Create pull request

## License

Internal use only - Confidential

## Support

- Issues: Contact Platform Engineering team
- Questions: See `SUPPORT.md`
- Escalations: Create P1 incident for critical issues

---

**Last Updated**: April 4, 2026  
**Version**: 1.0.0  
**Maintainer**: Engineering Team
