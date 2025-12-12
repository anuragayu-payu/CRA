# AWS Deployment Guide - Company Research Agent

## 🚀 Deployment Options

### Option 1: AWS Lambda (Serverless)

**1. Create Lambda Deployment Package:**
```bash
# Create deployment directory
mkdir lambda-deployment
cd lambda-deployment

# Copy your files
cp ../app.py .
cp ../requirements.txt .

# Install dependencies
pip install -r requirements.txt -t .

# Create deployment zip
zip -r company-research-agent.zip .
```

**2. Create Lambda Function:**
```bash
aws lambda create-function \
  --function-name company-research-agent \
  --runtime python3.9 \
  --role arn:aws:iam::YOUR-ACCOUNT:role/lambda-execution-role \
  --handler app.lambda_handler \
  --zip-file fileb://company-research-agent.zip \
  --timeout 30 \
  --memory-size 512
```

**3. Lambda Handler (add to app.py):**
```python
def lambda_handler(event, context):
    from agent import CompanyResearchAgent
    
    agent = CompanyResearchAgent()
    query = event.get('query', '')
    
    response = agent.process_query(query)
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'response': response
        })
    }
```

### Option 2: AWS ECS (Containerized)

**1. Create Dockerfile:**
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

**2. Build and Push to ECR:**
```bash
# Create ECR repository
aws ecr create-repository --repository-name company-research-agent

# Build and tag image
docker build -t company-research-agent .
docker tag company-research-agent:latest YOUR-ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/company-research-agent:latest

# Push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR-ACCOUNT.dkr.ecr.us-east-1.amazonaws.com
docker push YOUR-ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/company-research-agent:latest
```

**3. Create ECS Service:**
```bash
# Create task definition
aws ecs register-task-definition --cli-input-json file://task-definition.json

# Create service
aws ecs create-service \
  --cluster default \
  --service-name company-research-agent \
  --task-definition company-research-agent:1 \
  --desired-count 1
```

### Option 3: AWS EC2 (Virtual Machine)

**1. Launch EC2 Instance:**
```bash
# Launch Ubuntu instance
aws ec2 run-instances \
  --image-id ami-0c02fb55956c7d316 \
  --instance-type t3.micro \
  --key-name your-key-pair \
  --security-group-ids sg-your-security-group
```

**2. Setup Script (user-data.sh):**
```bash
#!/bin/bash
sudo apt update
sudo apt install -y python3 python3-pip git

# Clone your repository
git clone https://github.com/your-repo/company-research-agent.git
cd company-research-agent

# Install dependencies
pip3 install -r requirements.txt

# Set environment variables
export AWS_REGION=us-east-1
export SERP_API_KEY=your-serp-key

# Run the application
python3 app.py
```

## 🔧 AWS Configuration

### IAM Role Permissions:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel"
      ],
      "Resource": "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-sonnet-20240229-v1:0"
    },
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "*"
    }
  ]
}
```

### Environment Variables:
```bash
AWS_REGION=us-east-1
SERP_API_KEY=your-serp-api-key
```

## 🌐 API Gateway Integration

**1. Create API Gateway:**
```bash
aws apigateway create-rest-api --name company-research-api
```

**2. Create Resource and Method:**
```bash
# Create /agent resource
aws apigateway create-resource \
  --rest-api-id your-api-id \
  --parent-id root-resource-id \
  --path-part agent

# Create POST method
aws apigateway put-method \
  --rest-api-id your-api-id \
  --resource-id resource-id \
  --http-method POST \
  --authorization-type NONE
```

## 📊 Usage Examples

### Lambda Function URL:
```bash
curl -X POST https://your-lambda-url.lambda-url.us-east-1.on.aws/ \
  -H "Content-Type: application/json" \
  -d '{"query": "Tell me about Tesla"}'
```

### API Gateway:
```bash
curl -X POST https://your-api-id.execute-api.us-east-1.amazonaws.com/prod/agent \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Tesla"}'
```

### ECS Service:
```bash
curl -X POST http://your-alb-dns.us-east-1.elb.amazonaws.com/agent \
  -H "Content-Type: application/json" \
  -d '{"company_name": "PayU"}'
```

## 💰 Cost Optimization

- **Lambda**: Pay per request (cheapest for low usage)
- **ECS Fargate**: Pay per vCPU/memory hour
- **EC2**: Fixed hourly cost (cheapest for high usage)

## 🔒 Security Best Practices

- Use IAM roles instead of access keys
- Enable VPC for network isolation
- Use AWS Secrets Manager for API keys
- Enable CloudTrail for audit logging
- Use Application Load Balancer with SSL

## 📈 Monitoring

- CloudWatch Logs for application logs
- CloudWatch Metrics for performance
- X-Ray for distributed tracing
- AWS Config for compliance

Choose the deployment option based on your usage patterns and requirements!