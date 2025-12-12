# AWS Deployment Guide - Company Research Agent

This guide will help you deploy the Company Research Agent to AWS so it can be accessed via a public URL.

## Prerequisites

1. ✅ AWS Account (you mentioned you're logged in)
2. ✅ AWS CLI installed on your local machine
3. ✅ Docker installed (for local testing)
4. ✅ SERP API Key (for news fetching)

---

## Option 1: AWS App Runner (Recommended for Beginners) 🚀

**App Runner** is the easiest way to deploy containerized apps on AWS. It automatically handles scaling, load balancing, and HTTPS.

### Step 1: Prepare Your Code

1. **Ensure you have a `.env` file** (don't commit this to git):
   ```bash
   AWS_REGION=us-east-1
   SERP_API_KEY=your_serp_api_key_here
   ```

2. **Test locally first** (optional but recommended):
   ```bash
   # Build Docker image
   docker build -t company-research-agent .
   
   # Run locally
   docker run -p 8000:8000 --env-file .env company-research-agent
   
   # Test in another terminal
   curl http://localhost:8000/
   ```

### Step 2: Push Code to GitHub

1. Create a new repository on GitHub (if you haven't already)
2. Push your code:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
   git push -u origin main
   ```

### Step 3: Configure AWS IAM Permissions

1. **Go to AWS Console** → **IAM** → **Users** → Select your user
2. **Add permissions** → **Attach policies directly**
3. Add these policies:
   - `AmazonBedrockFullAccess` (for Claude API)
   - `AmazonEC2ContainerRegistryFullAccess` (if using ECR)
   - Or create a custom policy with minimal permissions (see below)

### Step 4: Enable Bedrock Access

1. **Go to AWS Console** → **Amazon Bedrock**
2. **Model access** → **Manage model access**
3. **Enable** `Claude 3 Sonnet` model
4. Wait for approval (usually instant)

### Step 5: Deploy via AWS App Runner

#### Method A: Using AWS Console (Easiest)

1. **Go to AWS Console** → **App Runner** → **Create service**

2. **Source configuration:**
   - Source: **GitHub**
   - Connect to GitHub (authorize AWS)
   - Repository: Select your repo
   - Branch: `main`
   - Deployment trigger: **Automatic**

3. **Build settings:**
   - Build command: Leave empty (App Runner auto-detects)
   - Runtime: **Python 3**
   - Build command: `pip install -r requirement.txt`
   - Start command: `uvicorn app:app --host 0.0.0.0 --port 8000`

4. **Service settings:**
   - Service name: `company-research-agent`
   - Virtual CPU: **0.25 vCPU** (free tier eligible)
   - Memory: **0.5 GB** (free tier eligible)
   - Port: **8000**

5. **Environment variables:**
   - `AWS_REGION` = `us-east-1` (or your preferred region)
   - `SERP_API_KEY` = `your_serp_api_key_here`

6. **Auto scaling:**
   - Min: **1**
   - Max: **5** (adjust as needed)

7. **Click "Create & Deploy"**

8. **Wait 5-10 minutes** for deployment

9. **Get your URL:**
   - Once deployed, you'll see a URL like: `https://xxxxx.us-east-1.awsapprunner.com`
   - This is your public API URL! 🎉

#### Method B: Using AWS CLI

```bash
# Install AWS CLI if not installed
# macOS: brew install awscli
# Linux: sudo apt-get install awscli

# Configure AWS credentials
aws configure
# Enter your Access Key ID
# Enter your Secret Access Key
# Enter region: us-east-1
# Enter output format: json

# Create apprunner-config.json
cat > apprunner-config.json << EOF
{
  "ServiceName": "company-research-agent",
  "SourceConfiguration": {
    "CodeRepository": {
      "RepositoryUrl": "https://github.com/YOUR_USERNAME/YOUR_REPO",
      "SourceCodeVersion": {
        "Type": "BRANCH",
        "Value": "main"
      }
    },
    "AutoDeploymentsEnabled": true
  },
  "InstanceConfiguration": {
    "Cpu": "0.25 vCPU",
    "Memory": "0.5 GB"
  },
  "AutoScalingConfigurationArn": "arn:aws:apprunner:us-east-1:ACCOUNT_ID:autoscalingconfiguration/default/1/00000000000000000000000000000001"
}
EOF

# Create the service (you'll need to set environment variables via console)
aws apprunner create-service --cli-input-json file://apprunner-config.json
```

### Step 6: Test Your Deployment

```bash
# Health check
curl https://YOUR_APP_RUNNER_URL/

# Test company research
curl -X POST https://YOUR_APP_RUNNER_URL/agent \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Tesla"}'
```

---

## Option 2: AWS Elastic Beanstalk (Alternative) 🌱

Elastic Beanstalk is another beginner-friendly option.

### Step 1: Install EB CLI

```bash
pip install awsebcli
```

### Step 2: Initialize Elastic Beanstalk

```bash
cd /Users/anurag.mishra/Downloads/CRA
eb init -p python-3.11 company-research-agent --region us-east-1
```

### Step 3: Create Environment

```bash
eb create company-research-agent-env
```

### Step 4: Set Environment Variables

```bash
eb setenv AWS_REGION=us-east-1 SERP_API_KEY=your_key_here
```

### Step 5: Deploy

```bash
eb deploy
```

### Step 6: Get URL

```bash
eb status
# Copy the CNAME URL
```

---

## Option 3: AWS Lambda + API Gateway (Serverless) ⚡

For serverless deployment (pay per request, very cost-effective).

**Note:** This requires refactoring the code. See `lambda_handler.py` (we'll create this).

---

## Testing Your Deployed API

Once deployed, test with:

### Using curl:
```bash
# Health check
curl https://YOUR_URL/

# Research a company
curl -X POST https://YOUR_URL/agent \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Tesla"}'
```

### Using Python:
```python
import requests

url = "https://YOUR_URL/agent"
response = requests.post(url, json={"company_name": "Tesla"})
print(response.json())
```

### Using Browser:
Visit: `https://YOUR_URL/docs` for interactive API documentation (FastAPI Swagger UI)

---

## Cost Estimation

### AWS App Runner:
- **Free tier:** 750 hours/month free for first 12 months
- **After free tier:** ~$0.007/hour = ~$5/month for 24/7 operation
- **Data transfer:** First 100 GB free, then $0.09/GB

### AWS Elastic Beanstalk:
- **EC2 t2.micro:** Free tier eligible (750 hours/month)
- **After free tier:** ~$8-10/month

### AWS Lambda (if we refactor):
- **First 1M requests:** Free
- **After:** $0.20 per 1M requests
- **Very cost-effective for low traffic**

---

## Troubleshooting

### Issue: "Access Denied" when calling Bedrock
**Solution:** 
1. Go to IAM → Your user → Add policy: `AmazonBedrockFullAccess`
2. Go to Bedrock → Model access → Enable Claude 3 Sonnet

### Issue: "SERP API Key not found"
**Solution:** 
1. Check environment variables in App Runner console
2. Ensure `.env` file is not used (use App Runner env vars instead)

### Issue: "Port 8000 not accessible"
**Solution:**
1. Check App Runner service settings
2. Ensure port is set to 8000
3. Check security groups (App Runner handles this automatically)

### Issue: "Build failed"
**Solution:**
1. Check build logs in App Runner console
2. Ensure `requirement.txt` has all dependencies
3. Test Docker build locally first

---

## Security Best Practices

1. **Never commit `.env` file** - Add to `.gitignore`
2. **Use AWS Secrets Manager** for production (advanced)
3. **Enable HTTPS only** (App Runner does this automatically)
4. **Set up CloudWatch alarms** for monitoring
5. **Use IAM roles** instead of access keys when possible

---

## Next Steps

1. ✅ Deploy using App Runner (easiest)
2. ✅ Test the API
3. ✅ Share the URL with users
4. 📊 Set up CloudWatch monitoring
5. 🔒 Review security settings
6. 📈 Monitor costs in AWS Billing Dashboard

---

## Quick Reference

- **App Runner Console:** https://console.aws.amazon.com/apprunner
- **Bedrock Console:** https://console.aws.amazon.com/bedrock
- **IAM Console:** https://console.aws.amazon.com/iam
- **CloudWatch Logs:** https://console.aws.amazon.com/cloudwatch

---

## Support

If you encounter issues:
1. Check CloudWatch logs in AWS Console
2. Review App Runner service logs
3. Test locally with Docker first
4. Verify all environment variables are set

Good luck with your deployment! 🚀

