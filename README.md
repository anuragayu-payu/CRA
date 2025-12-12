# Company Research Agent

AI-powered agent that researches companies and recommends industry-specific payment tools.

## Features
- Company research via Wikipedia
- Latest news integration
- Industry detection
- Payment tool recommendations by sector
- Conversational AI interface

## Setup

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Configure environment**:
Create `.env` file:
```
AWS_REGION=us-east-1
SERP_API_KEY=your_serp_api_key
```

3. **AWS Setup**:
- Configure AWS credentials (`aws configure`)
- Ensure Bedrock access for Claude 3 Sonnet

## Usage

### FastAPI Server
```bash
uvicorn app:app --reload
```
POST to `/agent` with `{"company_name": "Tesla"}`

### Conversational Agent
```bash
python agent.py
```
Chat naturally: "Tell me about Tesla"

### MCP Server
```bash
python mcp_server.py
```

## Payment Tools by Industry
- **Aviation**: Auth Capture, WhatsApp Commerce, Offer Engine, OTM, PG
- **Technology**: Recurring Payments, WhatsApp Commerce, EMI, Offer Engine, PG
- **Education**: EMI, Pay by Link, PG, Webfront, QR
- **Insurance**: Recurring, WhatsApp Commerce, IVS, PG, No Cost EMI, OTM