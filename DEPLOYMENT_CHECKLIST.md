# Deployment Checklist ✅

Use this checklist to ensure everything is ready before deploying.

## Pre-Deployment Checklist

### Code Preparation
- [x] Dockerfile updated to run FastAPI app
- [x] Requirements file includes all dependencies (boto3 added)
- [x] .gitignore created (to avoid committing .env)
- [x] .dockerignore created (to optimize Docker build)

### Environment Setup
- [ ] `.env` file created with:
  - [ ] `AWS_REGION=us-east-1` (or your preferred region)
  - [ ] `SERP_API_KEY=your_actual_key_here`
- [ ] Docker build tested locally: `docker build -t test .`
- [ ] Local test passed: `docker run -p 8000:8000 --env-file .env test`

### AWS Account Setup
- [ ] AWS account logged in
- [ ] AWS CLI configured (optional, for CLI deployment)
- [ ] IAM permissions checked:
  - [ ] User has `AmazonBedrockFullAccess` policy (or custom policy)
  - [ ] User has access to App Runner (default for most accounts)

### AWS Bedrock Setup
- [ ] Bedrock model access enabled:
  - [ ] Go to: https://console.aws.amazon.com/bedrock/
  - [ ] Click "Model access" → "Manage model access"
  - [ ] Enable "Claude 3 Sonnet"
  - [ ] Wait for approval

### GitHub Setup
- [ ] Code pushed to GitHub repository
- [ ] Repository is public or AWS has access (via OAuth)
- [ ] Main branch is set correctly

### Deployment
- [ ] App Runner service created
- [ ] GitHub repository connected
- [ ] Environment variables set:
  - [ ] `AWS_REGION`
  - [ ] `SERP_API_KEY`
- [ ] Build settings configured:
  - [ ] Build command: `pip install -r requirement.txt`
  - [ ] Start command: `uvicorn app:app --host 0.0.0.0 --port 8000`
- [ ] Service deployed successfully
- [ ] Service URL obtained

### Post-Deployment Testing
- [ ] Health check works: `curl https://YOUR_URL/`
- [ ] API endpoint works: `curl -X POST https://YOUR_URL/agent -H "Content-Type: application/json" -d '{"company_name": "Tesla"}'`
- [ ] Swagger UI accessible: `https://YOUR_URL/docs`
- [ ] Error handling tested (try invalid company name)

### Documentation
- [ ] API URL documented
- [ ] Usage examples created
- [ ] Team members notified of deployment

---

## Quick Test Commands

```bash
# 1. Test Docker build
docker build -t company-research-agent .

# 2. Test locally
docker run -p 8000:8000 --env-file .env company-research-agent

# 3. Test health endpoint (in another terminal)
curl http://localhost:8000/

# 4. Test API endpoint
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Tesla"}'
```

---

## Troubleshooting Quick Reference

| Issue | Solution |
|-------|----------|
| Build fails | Check requirement.txt, test Docker build locally |
| Bedrock access denied | Enable model access in Bedrock console |
| SERP API error | Check environment variable in App Runner |
| Port not accessible | Verify port 8000 in service settings |
| 500 Internal Error | Check CloudWatch logs in AWS Console |

---

## Estimated Time

- **First-time setup:** 15-20 minutes
- **Subsequent deployments:** 5-10 minutes (automatic via GitHub)

---

## Cost Monitoring

- [ ] CloudWatch alarms set up (optional)
- [ ] Billing alerts configured (recommended)
- [ ] Cost dashboard checked monthly

---

**Ready to deploy?** Follow `QUICK_START.md` for step-by-step instructions!

