# Quick Start - Deploy to AWS in 10 Minutes ⚡

## Prerequisites Checklist

- [ ] AWS Account (logged in)
- [ ] SERP API Key (get from https://serpapi.com/)
- [ ] GitHub account (for code hosting)

---

## Step-by-Step Deployment

### 1. Prepare Your Code (2 minutes)

```bash
# Navigate to project directory
cd /Users/anurag.mishra/Downloads/CRA

# Create .env file (if not exists)
cat > .env << EOF
AWS_REGION=us-east-1
SERP_API_KEY=your_serp_api_key_here
EOF

# Test Docker build (optional but recommended)
./deploy.sh
```

### 2. Push to GitHub (3 minutes)

```bash
# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Ready for AWS deployment"

# Create a new repository on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git branch -M main
git push -u origin main
```

### 3. Enable AWS Bedrock Access (2 minutes)

1. Go to: https://console.aws.amazon.com/bedrock/
2. Click **"Model access"** in left sidebar
3. Click **"Manage model access"**
4. Find **"Claude 3 Sonnet"** → Click **"Enable"**
5. Wait for approval (usually instant)

### 4. Deploy via AWS App Runner (3 minutes)

1. **Go to App Runner Console:**
   - https://console.aws.amazon.com/apprunner
   - Click **"Create service"**

2. **Source Configuration:**
   - Source: **GitHub**
   - Click **"Add new"** → Authorize AWS to access GitHub
   - Select your repository
   - Branch: **main**
   - Deployment trigger: **Automatic**

3. **Build Settings:**
   - Runtime: **Python 3**
   - Build command: `pip install -r requirement.txt`
   - Start command: `uvicorn app:app --host 0.0.0.0 --port 8000`

4. **Service Settings:**
   - Service name: `company-research-agent`
   - Virtual CPU: **0.25 vCPU**
   - Memory: **0.5 GB**
   - Port: **8000**

5. **Environment Variables:**
   - Click **"Add environment variable"**
   - Add:
     - Key: `AWS_REGION` → Value: `us-east-1`
     - Key: `SERP_API_KEY` → Value: `your_actual_serp_api_key`

6. **Click "Create & Deploy"**

7. **Wait 5-10 minutes** for deployment

### 5. Get Your Public URL 🎉

1. Once deployment completes, you'll see a **Service URL**
2. It looks like: `https://xxxxx.us-east-1.awsapprunner.com`
3. **This is your public API URL!**

---

## Test Your Deployment

### Option 1: Browser
Visit: `https://YOUR_URL/docs` for interactive API docs

### Option 2: curl
```bash
# Health check
curl https://YOUR_URL/

# Test company research
curl -X POST https://YOUR_URL/agent \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Tesla"}'
```

### Option 3: Python
```python
import requests

url = "https://YOUR_URL/agent"
response = requests.post(url, json={"company_name": "Tesla"})
print(response.json())
```

---

## Common Issues & Quick Fixes

### ❌ "Access Denied" when calling Bedrock
**Fix:** Go to IAM → Your user → Add policy: `AmazonBedrockFullAccess`

### ❌ "SERP API Key not found"
**Fix:** Check environment variables in App Runner → Configuration → Environment variables

### ❌ Build fails
**Fix:** 
1. Check App Runner logs
2. Ensure `requirement.txt` has all dependencies
3. Test Docker build locally: `docker build -t test .`

---

## Cost

- **First 12 months:** FREE (750 hours/month free tier)
- **After free tier:** ~$5/month for 24/7 operation
- **Very affordable!**

---

## Share Your API

Once deployed, anyone can use your API:

```bash
curl -X POST https://YOUR_URL/agent \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Any Company Name"}'
```

**That's it! Your agent is now live on the internet! 🚀**

---

## Need Help?

See detailed guide: `AWS_DEPLOYMENT_GUIDE.md`

