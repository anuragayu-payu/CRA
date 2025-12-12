# EC2 Basic Agent Deployment Guide

## 🚀 Quick Deployment Steps

### 1. Launch EC2 Instance
```bash
# Launch Ubuntu 22.04 LTS instance
aws ec2 run-instances \
  --image-id ami-0c7217cdde317cfec \
  --instance-type t3.micro \
  --key-name your-key-pair \
  --security-group-ids sg-your-security-group \
  --user-data file://ec2_basic_agent_setup.sh
```

### 2. Connect to EC2
```bash
# SSH into your instance
ssh -i your-key.pem ubuntu@your-ec2-public-ip
```

### 3. Copy Your Code
```bash
# Copy agent files to EC2
scp -i your-key.pem agent.py ubuntu@your-ec2-ip:/opt/company-research-agent/
scp -i your-key.pem tool_agent.py ubuntu@your-ec2-ip:/opt/company-research-agent/
scp -i your-key.pem requirements.txt ubuntu@your-ec2-ip:/opt/company-research-agent/
```

### 4. Configure Environment
```bash
# SSH into EC2 and configure
ssh -i your-key.pem ubuntu@your-ec2-public-ip

# Update environment variables
sudo nano /opt/company-research-agent/.env
# Add your SERP_API_KEY

# Configure AWS credentials
aws configure
```

### 5. Start the Service
```bash
# Start the basic agent service
sudo systemctl start company-research-agent

# Check status
sudo systemctl status company-research-agent

# View logs
sudo journalctl -u company-research-agent -f
```

## 🖥️ Manual Usage (Interactive)

### Connect and Run Manually
```bash
# SSH into EC2
ssh -i your-key.pem ubuntu@your-ec2-public-ip

# Navigate to app directory
cd /opt/company-research-agent

# Activate virtual environment
source venv/bin/activate

# Run basic agent interactively
python agent.py
```

### Example Session
```
🏢 Company Research Agent
Ask me about companies or PayU documentation! Type 'quit' to exit.

You: Tell me about Tesla
Agent: Here's what I found about Tesla:

📋 Summary: Tesla, Inc. is an American multinational automotive and clean energy company...

🏢 Sector: Technology
📅 Founded: 2003
👥 Key People: Martin Eberhard, Marc Tarpenning

💳 Recommended Payment Tools:
• Recurring Payments
• WhatsApp Commerce
• EMI
• Offer Engine
• Payment Gateway

You: quit
Agent: Goodbye! 👋
```

## 🔧 Service Management

### Control the Service
```bash
# Start service
sudo systemctl start company-research-agent

# Stop service
sudo systemctl stop company-research-agent

# Restart service
sudo systemctl restart company-research-agent

# Check status
sudo systemctl status company-research-agent

# View logs
sudo journalctl -u company-research-agent -f

# Enable auto-start on boot
sudo systemctl enable company-research-agent
```

### Update Code
```bash
# Copy new files
scp -i your-key.pem agent.py ubuntu@your-ec2-ip:/opt/company-research-agent/

# Restart service to pick up changes
sudo systemctl restart company-research-agent
```

## 🌐 Access via SSH Tunnel (Optional)

If you want to access the agent from your local machine:

```bash
# Create SSH tunnel
ssh -i your-key.pem -L 8080:localhost:8080 ubuntu@your-ec2-ip

# Then modify agent.py to run on port 8080 if needed
```

## 📊 Monitoring

### Check System Resources
```bash
# CPU and memory usage
htop

# Disk usage
df -h

# Service logs
sudo journalctl -u company-research-agent --since "1 hour ago"
```

### CloudWatch Integration (Optional)
```bash
# Install CloudWatch agent
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
sudo dpkg -i amazon-cloudwatch-agent.deb
```

## 🔒 Security Configuration

### Security Group Rules
- **SSH (22)**: Your IP only
- **Custom ports**: Only if needed for external access

### IAM Role (Recommended)
```bash
# Attach IAM role to EC2 instead of using access keys
aws ec2 associate-iam-instance-profile \
  --instance-id i-your-instance-id \
  --iam-instance-profile Name=EC2-Bedrock-Role
```

## 💰 Cost Optimization

- **t3.micro**: Free tier eligible (~$8.5/month after free tier)
- **t3.small**: ~$17/month (if you need more resources)
- **Stop instance** when not in use to save costs

## 🚨 Troubleshooting

### Common Issues
```bash
# Service won't start
sudo journalctl -u company-research-agent -n 50

# Python import errors
cd /opt/company-research-agent && source venv/bin/activate && python -c "import boto3"

# AWS credentials issues
aws sts get-caller-identity

# Network connectivity
curl -I https://en.wikipedia.org/api/rest_v1/
```

### Restart Everything
```bash
sudo systemctl restart company-research-agent
sudo systemctl status company-research-agent
```

This setup gives you a persistent, always-on basic agent that you can access via SSH for interactive company research!