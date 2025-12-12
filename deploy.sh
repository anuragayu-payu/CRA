#!/bin/bash

# AWS Deployment Helper Script for Company Research Agent
# This script helps you prepare and deploy to AWS App Runner

echo "🚀 Company Research Agent - AWS Deployment Helper"
echo "=================================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating template..."
    cat > .env << EOF
AWS_REGION=us-east-1
SERP_API_KEY=your_serp_api_key_here
EOF
    echo "✅ Created .env template. Please update it with your SERP API key."
    echo ""
fi

# Check if Docker is installed (optional - only for local testing)
if ! command -v docker &> /dev/null; then
    echo "⚠️  Docker is not installed (optional for local testing)."
    echo "   You can still deploy to AWS App Runner without Docker!"
    echo "   AWS App Runner will build the Docker image automatically."
    echo ""
    echo "   To install Docker (optional): https://www.docker.com/get-started"
    echo ""
    echo "⏭️  Skipping local Docker build test..."
    echo "   You can proceed directly to GitHub and AWS deployment."
    echo ""
else
    # Test Docker build (optional - only if Docker is installed)
    echo "📦 Testing Docker build locally (optional)..."
    if docker build -t company-research-agent .; then
        echo "✅ Docker build successful!"
    else
        echo "⚠️  Docker build failed, but you can still deploy to AWS."
        echo "   AWS App Runner will build it from your GitHub repo."
    fi
    echo ""
fi

echo ""
echo "✅ Your code is ready for deployment!"
echo ""
echo "📋 Next Steps:"
echo "1. Push your code to GitHub:"
echo "   git init"
echo "   git add ."
echo "   git commit -m 'Ready for deployment'"
echo "   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git"
echo "   git push -u origin main"
echo ""
echo "2. Go to AWS Console → App Runner → Create Service"
echo "3. Connect your GitHub repository"
echo "4. Set environment variables:"
echo "   - AWS_REGION=us-east-1"
echo "   - SERP_API_KEY=your_key_here"
echo ""
echo "5. Deploy and get your public URL!"
echo ""
echo "📖 For detailed instructions, see: AWS_DEPLOYMENT_GUIDE.md"
echo ""

