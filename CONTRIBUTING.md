# Contribution Guidelines

## Getting Started

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Write tests
5. Run tests: `pytest tests/ -v`
6. Commit: `git commit -am "Add feature"`
7. Push: `git push origin feature/my-feature`
8. Create a pull request

## Code Style

- Follow PEP 8
- Use type hints
- Add docstrings to all functions and classes
- Keep functions small and focused
- Use descriptive variable names

## Testing Requirements

- All guardrails changes must have tests
- All routing changes must have tests
- Aim for >80% test coverage

## Security Guidelines

- Never remove or bypass guardrails
- Always test with malicious inputs
- Review for PII exposure
- Log all violations

## Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

Types: feat, fix, docs, style, refactor, test, chore
Scopes: guardrails, routing, agents, retrieval, api

Example:
```
feat(guardrails): add new injection pattern detection

Detect template injection attacks using regex patterns.
Tested against common injection vectors.

Fixes #123
```

## Review Process

1. Author submits PR with description
2. Automated tests must pass
3. At least 1 code review required
4. Security review for guardrails changes
5. Merge to main
6. Deploy to staging first

## Reporting Issues

Use GitHub issues with:
- Clear title
- Description with steps to reproduce
- Expected vs actual behavior
- Environment details
- Screenshots/logs if applicable

## Documentation

- Update README.md for user-facing changes
- Update docstrings for code changes
- Add examples for new features
- Keep .github/copilot-instructions.md current
