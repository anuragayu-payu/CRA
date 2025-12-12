#!/bin/bash

# Git Push Script for Company Research Agent

echo "📦 Preparing to push code to GitHub..."

# Initialize git repository if not already done
if [ ! -d ".git" ]; then
    echo "🔧 Initializing git repository..."
    git init
fi

# Add remote repository
echo "🔗 Adding remote repository..."
git remote remove origin 2>/dev/null || true
git remote add origin https://github.com/anuragayu-payu/CRA.git

# Create .gitignore file
echo "📝 Creating .gitignore..."
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
myenv/
venv/
env/
ENV/

# Environment Variables
.env
.env.local
.env.production

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log

# Temporary files
*.tmp
*.temp
deployment/
*.zip

# AWS
.aws/
EOF

# Stage all files
echo "📋 Staging files..."
git add .

# Commit changes
echo "💾 Committing changes..."
git commit -m "Initial commit: Company Research Agent with AI-powered tools

Features:
- Company research via Wikipedia and SERP API
- AI-powered CEO/leadership search
- Industry-specific payment tool recommendations
- PayU documentation integration
- Multiple deployment options (FastAPI, MCP, Tool Agent)
- AWS deployment scripts and guides

Tools included:
- FastAPI server (app.py)
- Tool-based agent (tool_agent.py) 
- Basic chat agent (agent.py)
- MCP server (mcp_server.py)
- AWS deployment scripts
- Comprehensive documentation"

# Push to GitHub
echo "🚀 Pushing to GitHub..."
git branch -M main
git push -u origin main

echo "✅ Code successfully pushed to GitHub!"
echo ""
echo "📋 Repository Details:"
echo "Repository: https://github.com/anuragayu-payu/CRA"
echo "Branch: main"
echo ""
echo "🔗 Next Steps:"
echo "1. Visit the repository to verify files"
echo "2. Update README.md if needed"
echo "3. Set up GitHub Actions for CI/CD (optional)"
echo "4. Configure repository settings and permissions"