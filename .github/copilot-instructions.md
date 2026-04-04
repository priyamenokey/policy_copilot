# GitHub Copilot Instructions

## Project Overview

Policy & Incident Copilot is an internal assistant that helps employees:
1. Answer policy/procedure questions (single-agent mode)
2. Perform first-pass incident triage from user-reported symptoms and logs (multi-agent mode)

## Key Architecture

- **Single-Agent Mode**: Low-risk, straightforward policy questions → Direct retrieval + response
- **Multi-Agent Mode**: Complex incidents or high-risk requests → Planner → Researcher → Worker → Critic

## Code Organization

```
src/
├── copilot.py              # Main entry point with request processing
├── router.py               # Complexity classification (single vs multi)
├── config.py               # Configuration management
├── logger.py               # Structured logging with trace IDs
├── modes/                  # Agent mode implementations
├── guardrails/             # Safety checks (injection, PII, disallowed advice)
└── retrieval/              # Policy and incident database access
```

## Development Guidelines

1. **Trace IDs**: All operations must include trace ID for audit trail
2. **Guardrails**: All user inputs go through safety checks
3. **Logging**: Use structured logger with context
4. **Testing**: Write tests for guardrails and routing logic
5. **PII**: Never persist or log sensitive data

## When Adding Features

- Update policies in `data/policies/policies.json` for new company policies
- Add incident templates in `data/incident_templates/templates.json` for new incident types
- Extend guardrails patterns in `src/guardrails/guardrails.py` for new attack vectors
- Add corresponding tests in `tests/`

## Testing Before Commit

```bash
pytest tests/ -v
```

## Security First

- Never bypass guardrails
- Always redact PII before sending responses
- Block dangerous requests (disable MFA, bypass auth, etc.)
- Log all violations with trace IDs for audit

