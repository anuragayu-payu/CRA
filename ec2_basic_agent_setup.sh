#!/bin/bash

# EC2 Setup Script for Basic Agent (Simple Chat Interface)

echo "🚀 Setting up Company Research Agent on EC2..."

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install -y python3 python3-pip python3-venv git htop

# Create application directory
sudo mkdir -p /opt/company-research-agent
sudo chown ubuntu:ubuntu /opt/company-research-agent
cd /opt/company-research-agent

# Clone or copy your code (replace with your repo)
# git clone https://github.com/your-repo/company-research-agent.git .

# For now, we'll create the files directly
cat > requirements.txt << 'EOF'
fastapi
uvicorn
requests
boto3
python-dotenv
beautifulsoup4
EOF

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cat > .env << 'EOF'
AWS_REGION=us-east-1
SERP_API_KEY=your-serp-api-key-here
EOF

echo "📝 Please update .env file with your actual SERP API key"

# Create systemd service for auto-start
sudo tee /etc/systemd/system/company-research-agent.service > /dev/null << 'EOF'
[Unit]
Description=Company Research Agent
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/opt/company-research-agent
Environment=PATH=/opt/company-research-agent/venv/bin
ExecStart=/opt/company-research-agent/venv/bin/python agent.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable company-research-agent

echo "✅ Setup complete!"
echo ""
echo "📋 Next Steps:"
echo "1. Copy your agent.py and other Python files to /opt/company-research-agent/"
echo "2. Update .env file with your SERP API key"
echo "3. Configure AWS credentials: aws configure"
echo "4. Start the service: sudo systemctl start company-research-agent"
echo "5. Check status: sudo systemctl status company-research-agent"
echo "6. View logs: sudo journalctl -u company-research-agent -f"
echo ""
echo "🔧 Manual run (for testing):"
echo "cd /opt/company-research-agent && source venv/bin/activate && python agent.py"