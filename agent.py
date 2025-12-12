#!/usr/bin/env python3
import asyncio
import json
import re
from typing import List, Dict, Any
import requests
import boto3
import os
from dotenv import load_dotenv

# Load environment
load_dotenv()

SERP_API_KEY = os.getenv("SERP_API_KEY")
BEDROCK_REGION = os.getenv("AWS_REGION", "us-east-1")
MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"

class CompanyResearchAgent:
    def __init__(self):
        self.bedrock_client = boto3.client(
            service_name="bedrock-runtime",
            region_name=BEDROCK_REGION
        )
        self.conversation_history = []
        
    def invoke_bedrock_model(self, prompt):
        response = self.bedrock_client.invoke_model(
            modelId=MODEL_ID,
            contentType="application/json",
            accept="application/json",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 1000
            })
        )
        
        result_bytes = response["body"].read()
        result_str = result_bytes.decode("utf-8")
        result_json = json.loads(result_str)
        
        try:
            return result_json["content"][0]["text"]
        except Exception:
            return ""

    def fetch_wikipedia_data(self, company_name):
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

    def fetch_latest_news(self, company_name):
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

    def detect_industry(self, company_name, wiki_summary):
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

    def get_payment_tools(self, industry):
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

    def extract_from_summary(self, summary):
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

    def research_company(self, company_name: str):
        # Get Wikipedia data
        wiki_summary = self.fetch_wikipedia_data(company_name)
        
        # Get news
        news_snippets = self.fetch_latest_news(company_name)
        
        # Detect industry
        detected_industry = self.detect_industry(company_name, wiki_summary)
        
        # Extract data
        extracted_data = self.extract_from_summary(wiki_summary) if wiki_summary else {}
        
        # Build result
        result = {
            "summary": wiki_summary if wiki_summary else f"{company_name} is a company in the business sector.",
            "ceo": extracted_data.get("ceo"),
            "founded": extracted_data.get("founded"),
            "sector": detected_industry,
            "key_persons": extracted_data.get("key_persons", []),
            "latest_events": [item for item in news_snippets if item.strip()],
            "key_highlights": extracted_data.get("key_highlights", ["Leading company in its sector"]),
            "recommended_tools": self.get_payment_tools(detected_industry)
        }
        
        return result

    def process_query(self, user_input: str) -> str:
        # Add to conversation history
        self.conversation_history.append({"role": "user", "content": user_input})
        
        # Check if user is asking about a company
        company_patterns = [
            r"research (.+)",
            r"tell me about (.+)",
            r"information about (.+)",
            r"analyze (.+)",
            r"what do you know about (.+)",
            r"(.+) company",
            r"(.+) details"
        ]
        
        company_name = None
        for pattern in company_patterns:
            match = re.search(pattern, user_input, re.IGNORECASE)
            if match:
                company_name = match.group(1).strip()
                break
        
        if company_name:
            # Research the company
            company_data = self.research_company(company_name)
            
            # Generate conversational response
            prompt = f"""
You are a helpful company research assistant. A user asked about "{company_name}".

Here's the research data I found:
{json.dumps(company_data, indent=2)}

Provide a conversational, helpful response that includes:
1. Brief company overview
2. Key facts (founded year, key people if available)
3. Industry sector and highlights
4. Recommended payment tools for their industry

Be conversational and helpful, not just a data dump.
"""
            
            response = self.invoke_bedrock_model(prompt)
            
        else:
            # General conversation
            prompt = f"""
You are a helpful company research assistant. The user said: "{user_input}"

Respond helpfully. If they want company information, ask them to specify a company name.
Available capabilities:
- Research companies (Wikipedia + news)
- Provide industry analysis
- Recommend payment tools by sector
- Answer questions about companies

Be conversational and helpful.
"""
            
            response = self.invoke_bedrock_model(prompt)
        
        # Add response to history
        self.conversation_history.append({"role": "assistant", "content": response})
        
        return response

    def chat(self):
        print("🏢 Company Research Agent")
        print("Ask me about any company! Type 'quit' to exit.\n")
        
        while True:
            user_input = input("You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("Agent: Goodbye! 👋")
                break
            
            if not user_input:
                continue
            
            try:
                response = self.process_query(user_input)
                print(f"Agent: {response}\n")
            except Exception as e:
                print(f"Agent: Sorry, I encountered an error: {str(e)}\n")

if __name__ == "__main__":
    agent = CompanyResearchAgent()
    agent.chat()