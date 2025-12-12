#!/usr/bin/env python3
import asyncio
import json
import re
from typing import List, Dict, Any
import requests
import boto3
import os
from dotenv import load_dotenv
from bs4 import BeautifulSoup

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
            "Education": ["EMI", "Pay by Link", "Payment Gateway", "Webfront", "QR"]
        }
        return payment_tools.get(industry, ["Payment Gateway", "WhatsApp Commerce", "Offer Engine"])

    def research_company(self, company_name):
        # Get Wikipedia data
        wiki_summary = self.fetch_wikipedia_data(company_name)
        
        # Detect industry
        detected_industry = self.detect_industry(company_name, wiki_summary)
        
        # Extract basic info
        founded_year = None
        key_people = []
        
        if wiki_summary:
            # Extract founded year
            founded_match = re.search(r'(?:established|founded).*?in (\d{4})', wiki_summary, re.IGNORECASE)
            if founded_match:
                founded_year = founded_match.group(1)
            
            # Extract key people
            people_match = re.search(r'by ([A-Z][a-z]+ [A-Z][a-z]+) and ([A-Z][a-z]+ [A-Z][a-z]+)', wiki_summary)
            if people_match:
                key_people = [people_match.group(1), people_match.group(2)]
        
        return {
            "summary": wiki_summary if wiki_summary else f"{company_name} is a company in the {detected_industry} sector.",
            "founded": founded_year,
            "sector": detected_industry,
            "key_persons": key_people,
            "recommended_tools": self.get_payment_tools(detected_industry)
        }

    def get_recurring_payment_docs(self):
        return """
📋 PayU Recurring Payments Documentation

🔗 API Endpoint: https://secure.payu.in/_payment
🔑 Authentication: Merchant Key + Salt + Hash

📝 Key Parameters:
• txnid: Transaction ID
• amount: Payment amount  
• si: Subscription info (JSON)
• billingCycle: daily/weekly/monthly/yearly

💡 Use Cases:
• Subscription services
• Membership fees
• Utility bills
• Insurance premiums

🛠️ Integration: Hosted Checkout, APIs, Mobile SDKs
📚 Full docs: https://docs.payu.in/
"""
    
    def search_company_website(self, company_name):
        """Search company website for leadership info"""
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        
        # Common company website patterns
        website_urls = [
            f"https://{company_name.lower().replace(' ', '')}.com/about",
            f"https://{company_name.lower().replace(' ', '')}.com/leadership",
            f"https://www.{company_name.lower().replace(' ', '')}.com/about"
        ]
        
        # Special cases for known companies
        special_urls = {
            "tesla": ["https://www.tesla.com/about"],
            "microsoft": ["https://www.microsoft.com/en-us/about"],
            "payu": ["https://www.payu.in/about"]
        }
        
        if company_name.lower() in special_urls:
            website_urls.extend(special_urls[company_name.lower()])
        
        leadership_info = []
        
        for url in website_urls:
            try:
                resp = requests.get(url, headers=headers, timeout=10)
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.content, 'html.parser')
                    text = soup.get_text().lower()
                    
                    # Enhanced patterns for website content
                    patterns = {
                        "CEO": [r'ceo[:\s]*([a-z\s]+)', r'chief executive officer[:\s]*([a-z\s]+)'],
                        "CFO": [r'cfo[:\s]*([a-z\s]+)', r'chief financial officer[:\s]*([a-z\s]+)']
                    }
                    
                    for role, role_patterns in patterns.items():
                        for pattern in role_patterns:
                            matches = re.findall(pattern, text)
                            for match in matches:
                                name = match.strip().title()
                                if len(name) > 3 and len(name) < 50:
                                    leadership_info.append(f"{role}: {name}")
                    
                    if leadership_info:
                        return leadership_info[:3]
                        
            except Exception:
                continue
        
        return leadership_info
    
    def search_company_leadership(self, company_name):
        """Search for current leadership of a company"""
        leadership_info = []
        
        # First try company website
        website_results = self.search_company_website(company_name)
        if website_results:
            leadership_info.extend(website_results)
        
        return leadership_info if leadership_info else ["Leadership information not found. Try checking company's official website."]

    def process_query(self, user_input: str) -> str:
        # Check if user is asking for documentation
        if "documentation" in user_input.lower() or "docs" in user_input.lower():
            if "recurring" in user_input.lower():
                return f"Here's the documentation for recurring payments:\n\n{self.get_recurring_payment_docs()}"
            else:
                return "I can provide PayU recurring payments documentation. Ask me about 'recurring payments documentation'."
        
        # Check if user is asking about a company
        company_patterns = [
            r"tell me about (.+)",
            r"research (.+)",
            r"information about (.+)",
            r"analyze (.+)",
            r"what do you know about (.+)",
            r"(.+) details",
            r"(.+) company",
            r"about (.+)"
        ]
        
        # Check for company research first
        for pattern in company_patterns:
            match = re.search(pattern, user_input.lower())
            if match:
                company_name = match.group(1).strip()
                
                # Fix common typos
                name_fixes = {
                    "microsof": "microsoft",
                    "googl": "google",
                    "appl": "apple",
                    "tesl": "tesla"
                }
                
                if company_name in name_fixes:
                    company_name = name_fixes[company_name]
                
                if "ceo" not in company_name and "leadership" not in company_name:
                    company_data = self.research_company(company_name)
                    
                    response = f"Here's what I found about {company_name.title()}:\n\n"
                    
                    # Show full summary if it's meaningful, otherwise show shorter version
                    if len(company_data['summary']) > 50 and "is a company in the" not in company_data['summary']:
                        response += f"📋 Summary: {company_data['summary'][:300]}...\n\n"
                    else:
                        response += f"📋 Summary: {company_data['summary']}\n\n"
                    
                    response += f"🏢 Sector: {company_data['sector']}\n"
                    if company_data['founded']:
                        response += f"📅 Founded: {company_data['founded']}\n"
                    if company_data['key_persons']:
                        response += f"👥 Key People: {', '.join(company_data['key_persons'])}\n"
                    
                    response += f"\n💳 Recommended Payment Tools:\n"
                    for tool in company_data['recommended_tools']:
                        response += f"• {tool}\n"
                    
                    return response
        
        # Check if user is asking for leadership/executives
        leadership_patterns = [
            r"(.+) (?:ceo|cfo|cto|executives|leadership|management)",
            r"(?:ceo|cfo|cto|executives|leadership) (?:of )?(.+)",
            r"who (?:is|are) (?:the )?(?:ceo|cfo|executives) (?:of )?(.+)",
            r"current (?:ceo|leadership|executives) (?:of )?(.+)"
        ]
        
        for pattern in leadership_patterns:
            match = re.search(pattern, user_input.lower())
            if match:
                company_name = match.group(1).strip()
                leadership_info = self.search_company_leadership(company_name)
                
                response = f"Here's the leadership information for {company_name}:\n\n"
                for info in leadership_info:
                    response += f"• {info}\n"
                
                response += "\nNote: Information sourced from public records. For current details, check company website."
                return response
        
        # Check if it's a simple company name
        simple_company_match = re.match(r'^([a-zA-Z]+)\s*(?:details?)?$', user_input.strip())
        if simple_company_match:
            company_name = simple_company_match.group(1).lower()
            
            # Fix common typos
            name_fixes = {
                "microsof": "microsoft",
                "microsoft": "microsoft",
                "googl": "google",
                "google": "google",
                "apple": "apple",
                "tesla": "tesla",
                "amazon": "amazon"
            }
            
            if company_name in name_fixes:
                fixed_name = name_fixes[company_name]
                company_data = self.research_company(fixed_name)
                
                response = f"Here's what I found about {fixed_name.title()}:\n\n"
                
                if len(company_data['summary']) > 50 and "is a company in the" not in company_data['summary']:
                    response += f"📋 Summary: {company_data['summary'][:300]}...\n\n"
                else:
                    response += f"📋 Summary: {company_data['summary']}\n\n"
                
                response += f"🏢 Sector: {company_data['sector']}\n"
                if company_data['founded']:
                    response += f"📅 Founded: {company_data['founded']}\n"
                if company_data['key_persons']:
                    response += f"👥 Key People: {', '.join(company_data['key_persons'])}\n"
                
                response += f"\n💳 Recommended Payment Tools:\n"
                for tool in company_data['recommended_tools']:
                    response += f"• {tool}\n"
                
                return response
        
        # Simple response for other queries
        return "I'm a Company Research Agent. I can help with:\n• Company research\n• Leadership/executive search\n• Payment tool recommendations\n• PayU documentation\n\nTry asking: 'Microsoft details' or 'Tesla CEO' or 'recurring payments documentation'"

    def chat(self):
        print("🏢 Company Research Agent")
        print("Ask me about companies or PayU documentation! Type 'quit' to exit.\n")
        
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