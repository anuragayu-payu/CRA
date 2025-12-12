#!/bin/bash

# AWS Deployment Script for Company Research Agent

echo "🚀 Deploying Company Research Agent to AWS..."

# Configuration
FUNCTION_NAME="company-research-agent"
REGION="us-east-1"
ROLE_NAME="lambda-execution-role"

# Create deployment package
echo "📦 Creating deployment package..."
mkdir -p deployment
cp *.py deployment/
cp requirements.txt deployment/
cd deployment

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt -t .

# Create ZIP file
echo "🗜️ Creating ZIP package..."
zip -r ../company-research-agent.zip . -x "*.pyc" "__pycache__/*"
cd ..

# Check if IAM role exists
echo "🔐 Checking IAM role..."
ROLE_ARN=$(aws iam get-role --role-name $ROLE_NAME --query 'Role.Arn' --output text 2>/dev/null)

if [ $? -ne 0 ]; then
    echo "Creating IAM role..."
    
    # Create trust policy
    cat > trust-policy.json << EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF

    # Create IAM role
    aws iam create-role \
        --role-name $ROLE_NAME \
        --assume-role-policy-document file://trust-policy.json

    # Attach basic execution policy
    aws iam attach-role-policy \
        --role-name $ROLE_NAME \
        --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

    # Create and attach Bedrock policy
    cat > bedrock-policy.json << EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel"
      ],
      "Resource": "*"
    }
  ]
}
EOF

    aws iam create-policy \
        --policy-name BedrockInvokePolicy \
        --policy-document file://bedrock-policy.json

    ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
    aws iam attach-role-policy \
        --role-name $ROLE_NAME \
        --policy-arn arn:aws:iam::$ACCOUNT_ID:policy/BedrockInvokePolicy

    ROLE_ARN="arn:aws:iam::$ACCOUNT_ID:role/$ROLE_NAME"
    
    echo "⏳ Waiting for role to be ready..."
    sleep 10
fi

echo "Using IAM Role: $ROLE_ARN"

# Check if Lambda function exists
echo "🔍 Checking if Lambda function exists..."
aws lambda get-function --function-name $FUNCTION_NAME --region $REGION > /dev/null 2>&1

if [ $? -eq 0 ]; then
    echo "📝 Updating existing Lambda function..."
    aws lambda update-function-code \
        --function-name $FUNCTION_NAME \
        --zip-file fileb://company-research-agent.zip \
        --region $REGION
else
    echo "🆕 Creating new Lambda function..."
    aws lambda create-function \
        --function-name $FUNCTION_NAME \
        --runtime python3.9 \
        --role $ROLE_ARN \
        --handler lambda_handler.lambda_handler \
        --zip-file fileb://company-research-agent.zip \
        --timeout 30 \
        --memory-size 512 \
        --region $REGION \
        --environment Variables='{AWS_REGION=us-east-1}'
fi

# Create function URL
echo "🌐 Creating function URL..."
aws lambda create-function-url-config \
    --function-name $FUNCTION_NAME \
    --auth-type NONE \
    --cors 'AllowCredentials=false,AllowHeaders=content-type,AllowMethods=POST,AllowOrigins=*' \
    --region $REGION 2>/dev/null

# Get function URL
FUNCTION_URL=$(aws lambda get-function-url-config \
    --function-name $FUNCTION_NAME \
    --region $REGION \
    --query 'FunctionUrl' \
    --output text 2>/dev/null)

echo "✅ Deployment complete!"
echo ""
echo "📋 Deployment Details:"
echo "Function Name: $FUNCTION_NAME"
echo "Region: $REGION"
echo "Function URL: $FUNCTION_URL"
echo ""
echo "🧪 Test your deployment:"
echo "curl -X POST $FUNCTION_URL \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{\"query\": \"Who is the CEO of Tesla?\"}'"
echo ""
echo "🔧 Available queries:"
echo "  - \"Tell me about Tesla\""
echo "  - \"Who is the CEO of PayU?\""
echo "  - \"Payment tools for healthcare\""
echo "  - \"Show me recurring payments docs\""

# Cleanup
rm -rf deployment
rm -f company-research-agent.zip trust-policy.json bedrock-policy.json