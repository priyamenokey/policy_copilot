# Deployment Guide

## Prerequisites

- Python 3.8+
- Docker (recommended)
- Anthropic API key
- PostgreSQL (for production logging, optional)

## Local Development

### 1. Setup

```bash
git clone <repo-url>
cd policy-incident-copilot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API key
```

### 2. Run Locally

**CLI mode:**
```bash
python main.py
```

**API server mode:**
```bash
pip install uvicorn fastapi
python server.py
# Access at http://localhost:8000
# Docs at http://localhost:8000/docs
```

### 3. Test

```bash
pytest tests/ -v
```

## Docker Deployment

### Build Image

```bash
docker build -t policy-copilot:1.0.0 .
```

### Run Container

```bash
docker run -e ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY \
           -e LOG_LEVEL=INFO \
           -p 8000:8000 \
           policy-copilot:1.0.0
```

### Docker Compose

```yaml
version: '3.8'
services:
  copilot:
    build: .
    ports:
      - "8000:8000"
    environment:
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
      LOG_LEVEL: INFO
    volumes:
      - ./logs:/app/logs
```

Run with:
```bash
docker-compose up
```

## Kubernetes Deployment

### 1. Create Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: policy-copilot
  labels:
    app: policy-copilot
spec:
  replicas: 3
  selector:
    matchLabels:
      app: policy-copilot
  template:
    metadata:
      labels:
        app: policy-copilot
    spec:
      containers:
      - name: copilot
        image: policy-copilot:1.0.0
        ports:
        - containerPort: 8000
        env:
        - name: ANTHROPIC_API_KEY
          valueFrom:
            secretKeyRef:
              name: copilot-secrets
              key: api-key
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
---
apiVersion: v1
kind: Service
metadata:
  name: policy-copilot-service
spec:
  selector:
    app: policy-copilot
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

### 2. Create Secret

```bash
kubectl create secret generic copilot-secrets \
  --from-literal=api-key=$ANTHROPIC_API_KEY
```

### 3. Deploy

```bash
kubectl apply -f deployment.yaml
```

## Production Checklist

- [ ] Update policies in `data/policies/`
- [ ] Configure all incident templates in `data/incident_templates/`
- [ ] Set `PII_REDACTION_ENABLED=true`
- [ ] Set `ENABLE_PROMPT_INJECTION_CHECK=true`
- [ ] Set `LOG_LEVEL=INFO` (not DEBUG)
- [ ] Set up secure secret management
- [ ] Configure HTTPS/TLS
- [ ] Set up monitoring and alerting
- [ ] Configure log aggregation
- [ ] Set up backup strategies
- [ ] Run full security audit
- [ ] Prepare incident response plan
- [ ] Document API endpoints
- [ ] Set up rate limiting
- [ ] Enable audit logging

## Monitoring

### Logs

```bash
# Tail live logs
docker logs -f policy-copilot

# View from file
tail -f logs/copilot.log

# Filter by trace ID
grep "trace_id" logs/copilot.log | jq .
```

### Metrics to Monitor

- Request latency (target: <2s)
- Error rate (target: <0.1%)
- Guardrail violations (monitor for attacks)
- PII detection rate
- Agent step count distribution

### Health Check

```bash
curl http://localhost:8000/health
```

## Scaling

### Horizontal Scaling
- Run multiple instances behind load balancer
- Use shared policy database
- Consider caching layer (Redis)

### Vertical Scaling
- Increase MAX_TOKENS for longer responses
- Increase MAX_AGENT_STEPS if needed
- Use larger instance type for multi-agent

## Troubleshooting

### High Error Rates
1. Check API key validity
2. Verify policy database accessibility
3. Check network connectivity
4. Review error logs with trace IDs

### Slow Responses
1. Check agent step count
2. Verify policy retrieval performance
3. Monitor resource usage
4. Consider caching frequently accessed policies

### High PII Detection Rate
1. Review detected patterns
2. Adjust detection sensitivity if needed
3. Train team on what triggers detection
4. Audit for actual data exposure

## Rollback Plan

1. Keep previous image tagged
2. Update deployment to previous version
3. Drain connections gracefully
4. Verify health checks pass

```bash
docker pull policy-copilot:1.0.0-previous
docker tag policy-copilot:1.0.0-previous policy-copilot:latest
# Redeploy
```

## Migration from Old System

1. Set up new system parallel to old
2. Route small % of traffic to new system
3. Monitor error rates and latency
4. Gradually increase traffic percentage
5. Switch fully once verified
6. Keep old system as fallback for 30 days
