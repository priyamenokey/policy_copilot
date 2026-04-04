# Security Policy

## Reporting Security Vulnerabilities

**DO NOT** create public issues for security vulnerabilities.

Please email security@company.com with:
- Description of vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

We will respond within 24 hours.

## Security Features

### 1. Prompt Injection Protection
- Pattern-based detection of common injection techniques
- Template injection blocking ({{...}}, <script>)
- Regular expression-based scanning

### 2. PII Detection & Redaction
- Detects emails, phone numbers, SSN, credit cards, IP addresses
- Automatic redaction before responses
- Audit logging of detected PII

### 3. Disallowed Advice Blocking
- Refuses to disable MFA, bypass authentication
- Blocks requests to modify compliance records
- Prevents unauthorized privilege escalation

### 4. Access Controls
- All requests go through guardrails
- No override flags for security checks
- Audit trail for all violations

## Security Best Practices

### For Deployment
1. Use secret management system for API keys
2. Enable PII redaction in production
3. Monitor for repeated guardrail violations
4. Review logs regularly for attacks
5. Keep dependencies updated
6. Use HTTPS for API endpoints
7. Implement rate limiting
8. Enable audit logging

### For Development
1. Never hardcode credentials
2. Test with malicious inputs
3. Use type hints to catch errors
4. Validate all user inputs
5. Keep security tests updated
6. Review dependencies for vulnerabilities

## Known Limitations

- Guardrails use regex patterns (not perfect detection)
- PII detection may have false positives/negatives
- Multi-agent mode requires human oversight for critical decisions
- Does not protect against network-level attacks

## Vulnerability Response

1. Vulnerability confirmed
2. Severity assessment
3. Patch development and testing
4. Security advisory prepared
5. Coordinated disclosure
6. Deployment to production

## Compliance

- SOC 2 compliance in progress
- GDPR-compliant PII handling
- Audit logging for compliance
- Security reviews quarterly
