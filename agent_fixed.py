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
            f"https://{company_name.lower().replace(' ', '')}.com/team",
            f"https://www.{company_name.lower().replace(' ', '')}.com/about",
            f"https://www.{company_name.lower().replace(' ', '')}.com/leadership"
        ]
        
        # Special cases for known companies
        special_urls = {
            "tesla": ["https://www.tesla.com/about", "https://ir.tesla.com/corporate-governance/management"],
            "microsoft": ["https://www.microsoft.com/en-us/about/corporate-responsibility/leadership"],
            "payu": ["https://corporate.payu.com/about-us/", "https://www.payu.in/about"]
        }
        
        if company_name.lower() in special_urls:
            website_urls.extend(special_urls[company_name.lower()])
        
        leadership_info = []
        
        for url in website_urls:
            try:
                resp = requests.get(url, headers=headers, timeout=10)
                if resp.status_code == 200:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(resp.content, 'html.parser')
                    text = soup.get_text().lower()
                    
                    import re
                    # Enhanced patterns for website content
                    patterns = {
                        "CEO": [r'ceo[:\s]*([a-z\s]+)', r'chief executive officer[:\s]*([a-z\s]+)'],
                        "CFO": [r'cfo[:\s]*([a-z\s]+)', r'chief financial officer[:\s]*([a-z\s]+)'],
                        "CTO": [r'cto[:\s]*([a-z\s]+)', r'chief technology officer[:\s]*([a-z\s]+)'],
                        "President": [r'president[:\s]*([a-z\s]+)']
                    }
                    
                    for role, role_patterns in patterns.items():
                        for pattern in role_patterns:
                            matches = re.findall(pattern, text)
                            for match in matches:
                                name = match.strip().title()
                                if len(name) > 3 and len(name) < 50:  # Basic validation
                                    leadership_info.append(f"{role}: {name}")
                    
                    if leadership_info:
                        return leadership_info[:5]  # Limit results
                        
            except Exception:
                continue
        
        return leadership_info
    
    def search_company_leadership(self, company_name):
        """Search for current leadership of a company"""
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        
        leadership_info = []
        
        # First try company website
        website_results = self.search_company_website(company_name)
        if website_results:
            leadership_info.extend(website_results)
        
        # If no website results, try Wikipedia
        if not leadership_info:
            search_terms = [
                f"{company_name}_leadership".replace(" ", "_"),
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
                                if extract:
                                    import re
                                    # Look for current leadership
                                    patterns = [
                                        r'CEO[:\s]+([A-Z][a-z]+ [A-Z][a-z]+)',
                                        r'led by ([A-Z][a-z]+ [A-Z][a-z]+)',
                                        r'current CEO[:\s]+([A-Z][a-z]+ [A-Z][a-z]+)'
                                    ]
                                    
                                    for pattern in patterns:
                                        matches = re.findall(pattern, extract)
                                        for match in matches:
                                            leadership_info.append(f"CEO: {match}")
                                    
                                    if leadership_info:
                                        break
                                        
                except Exception:
                    continue
        
        return leadership_info if leadership_info else ["Leadership information not found. Try checking company's official website or recent press releases."]

    def process_query(self, user_input: str) -> str:
        # Check if user is asking for documentation
        if "documentation" in user_input.lower() or "docs" in user_input.lower():
            if "recurring" in user_input.lower():
                return f"Here's the documentation for recurring payments:\n\n{self.get_recurring_payment_docs()}"
            else:
                return "I can provide PayU recurring payments documentation. Ask me about 'recurring payments documentation'."
        
        # Check if user is asking for leadership/executives
        leadership_patterns = [
            r"(.+) (?:ceo|cfo|cto|executives|leadership|management)",
            r"(?:ceo|cfo|cto|executives|leadership) (?:of )?(.+)",
            r"who (?:is|are) (?:the )?(?:ceo|cfo|executives) (?:of )?(.+)",
            r"current (?:ceo|leadership|executives) (?:of )?(.+)"
        ]
        
        import re
        for pattern in leadership_patterns:
            match = re.search(pattern, user_input.lower())
            if match:
                company_name = match.group(1).strip()
                leadership_info = self.search_company_leadership(company_name)
                
                response = f"Here's the leadership information for {company_name}:\n\n"
                for info in leadership_info:
                    response += f"• {info}\n"
                
                response += "\nNote: Information sourced from public records. For current details, check company website or recent press releases."
                return response
        
        # Simple response for other queries
        return "I'm a Company Research Agent. I can help with:\n• Company research\n• Leadership/executive search\n• Payment tool recommendations\n• PayU documentation\n\nTry asking: 'Tesla CEO' or 'PayU executives' or 'recurring payments documentation'"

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