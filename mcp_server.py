#!/usr/bin/env python3
import asyncio
import json
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
import requests
import boto3
import os
import re
from dotenv import load_dotenv

# Load environment
load_dotenv()

SERP_API_KEY = os.getenv("SERP_API_KEY")
BEDROCK_REGION = os.getenv("AWS_REGION", "us-east-1")
MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"

# Bedrock client
bedrock_client = boto3.client(
    service_name="bedrock-runtime",
    region_name=BEDROCK_REGION
)

def invoke_bedrock_model(prompt):
    response = bedrock_client.invoke_model(
        modelId=MODEL_ID,
        contentType="application/json",
        accept="application/json",
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 500
        })
    )
    
    result_bytes = response["body"].read()
    result_str = result_bytes.decode("utf-8")
    result_json = json.loads(result_str)
    
    try:
        return result_json["content"][0]["text"]
    except Exception:
        return ""

def fetch_wikipedia_data(company_name):
    headers = {'User-Agent': 'CompanyResearchAgent/1.0'}
    
    search_terms = [
        f"Tesla,_Inc." if "tesla" in company_name.lower() else f"{company_name}_Inc".replace(" ", "_"),
        f"{company_name}_company".replace(" ", "_"),
        f"IndiGo" if "indigo" in company_name.lower() else company_name.replace(" ", "_"),
        company_name.replace(" ", "_")
    ]
    
    for term in search_terms:
        try:
            url = f"https://en.wikipedia.org/w/api.php"
            params = {
                "action": "query",
                "format": "json",
                "titles": term,
                "prop": "extracts",
                "exintro": True,
                "explaintext": True
            }
            
            resp = requests.get(url, params=params, headers=headers, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                pages = data.get("query", {}).get("pages", {})
                
                for page_id, page_data in pages.items():
                    if page_id != "-1":
                        extract = page_data.get("extract", "")
                        if extract and any(keyword in extract.lower() for keyword in ["company", "airline", "founded", "ceo"]):
                            return extract
        except Exception:
            continue
    
    return ""

def fetch_latest_news(company_name):
    url = "https://serpapi.com/search.json"
    params = {
        "engine": "google_news",
        "q": company_name,
        "api_key": SERP_API_KEY,
        "num": 5
    }
    news_snippets = []
    try:
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code == 200:
            results = resp.json().get("news_results", [])
            for item in results:
                news_snippets.append(item.get("snippet", "")[:300])
    except Exception:
        pass
    return news_snippets

def detect_industry(company_name, wiki_summary):
    text = f"{company_name} {wiki_summary}".lower()
    
    industry_keywords = {
        "Aviation": ["airline", "aircraft", "aviation", "flight", "airport"],
        "Technology": ["software", "tech", "digital", "app", "platform", "AI", "cloud"],
        "Banking": ["bank", "financial", "credit", "loan", "investment"],
        "Healthcare": ["hospital", "medical", "health", "pharmaceutical", "drug"],
        "Retail": ["retail", "store", "shopping", "ecommerce", "marketplace"],
        "Manufacturing": ["manufacturing", "factory", "production", "industrial"],
        "Energy": ["oil", "gas", "energy", "power", "electricity", "renewable"],
        "Education": ["education", "school", "university", "college", "learning", "academic"]
    }
    
    for industry, keywords in industry_keywords.items():
        if any(keyword in text for keyword in keywords):
            return industry
    return "Business"

def get_payment_tools(industry):
    payment_tools = {
        "Aviation": ["Auth Capture", "WhatsApp Commerce", "Offer Engine", "OTM", "Payment Gateway"],
        "Technology": ["Recurring Payments", "WhatsApp Commerce", "EMI", "Offer Engine", "Payment Gateway"],
        "Banking": ["Recurring Payments", "No Cost EMI", "Payment Gateway", "Auth Capture"],
        "Healthcare": ["Recurring Payments", "WhatsApp Commerce", "No Cost EMI", "OTM", "Payment Gateway"],
        "Retail": ["Recurring Payments", "WhatsApp Commerce", "EMI", "Offer Engine", "Payment Gateway"],
        "Manufacturing": ["Auth Capture", "WhatsApp Commerce", "Offer Engine", "Payment Gateway"],
        "Energy": ["Recurring Payments", "WhatsApp Commerce", "No Cost EMI", "OTM", "Payment Gateway"],
        "Insurance": ["Recurring Payments", "WhatsApp Commerce", "IVS", "Payment Gateway", "No Cost EMI", "OTM"],
        "Education": ["EMI", "Pay by Link", "Payment Gateway", "Webfront", "QR"]
    }
    return payment_tools.get(industry, ["Payment Gateway", "WhatsApp Commerce", "Offer Engine"])

def extract_from_summary(summary):
    data = {}
    
    # Extract founded year
    founded_patterns = [
        r'established.*?in (\d{4})',
        r'founded.*?in (\d{4})',
        r'in (\d{4}).*?established',
        r'(\d{4}).*?established'
    ]
    for pattern in founded_patterns:
        match = re.search(pattern, summary, re.IGNORECASE)
        if match:
            data['founded'] = match.group(1)
            break
    
    # Extract key people
    people_patterns = [
        r'by ([A-Z][a-z]+ [A-Z][a-z]+) and ([A-Z][a-z]+ [A-Z][a-z]+)',
        r'founders?:?\s*([A-Z][a-z]+ [A-Z][a-z]+).*?and\s*([A-Z][a-z]+ [A-Z][a-z]+)'
    ]
    for pattern in people_patterns:
        match = re.search(pattern, summary, re.IGNORECASE)
        if match:
            data['key_persons'] = [match.group(1), match.group(2)]
            break
    
    # Extract highlights
    highlights = []
    if 'largest airline' in summary.lower():
        highlights.append("Largest airline in India")
    
    market_match = re.search(r'(\d+\.\d+)%.*?market share', summary)
    if market_match:
        highlights.append(f"{market_match.group(1)}% domestic market share")
    
    dest_match = re.search(r'(\d+) destinations', summary)
    if dest_match:
        highlights.append(f"Serves {dest_match.group(1)} destinations")
        
    flights_match = re.search(r'(\d+,?\d+) daily flights', summary)
    if flights_match:
        highlights.append(f"Operates {flights_match.group(1)} daily flights")
    
    data['key_highlights'] = highlights
    return data

async def research_company(company_name: str):
    # Get Wikipedia data
    wiki_summary = fetch_wikipedia_data(company_name)
    
    # Get news
    news_snippets = fetch_latest_news(company_name)
    
    # Detect industry
    detected_industry = detect_industry(company_name, wiki_summary)
    
    # Extract data
    extracted_data = extract_from_summary(wiki_summary) if wiki_summary else {}
    
    # Build result
    result = {
        "summary": wiki_summary if wiki_summary else f"{company_name} is a company in the business sector.",
        "ceo": extracted_data.get("ceo"),
        "founded": extracted_data.get("founded"),
        "sector": detected_industry,
        "key_persons": extracted_data.get("key_persons", []),
        "latest_events": [item for item in news_snippets if item.strip()],
        "key_highlights": extracted_data.get("key_highlights", ["Leading company in its sector"]),
        "recommended_tools": get_payment_tools(detected_industry)
    }
    
    return result

# Create MCP server
server = Server("company-research-agent")

@server.list_tools()
async def list_tools():
    return [
        Tool(
            name="research_company",
            description="Research a company and get structured information including summary, CEO, founded year, sector, key people, highlights, and recommended payment tools",
            inputSchema={
                "type": "object",
                "properties": {
                    "company_name": {
                        "type": "string",
                        "description": "Name of the company to research"
                    }
                },
                "required": ["company_name"]
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "research_company":
        company_name = arguments.get("company_name")
        if not company_name:
            raise ValueError("company_name is required")
        
        result = await research_company(company_name)
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    else:
        raise ValueError(f"Unknown tool: {name}")

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())