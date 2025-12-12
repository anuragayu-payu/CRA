#!/usr/bin/env python3
import json
import re
import requests
import boto3
import os
from dotenv import load_dotenv
from bs4 import BeautifulSoup

load_dotenv()

class ToolBasedAgent:
    def __init__(self):
        self.bedrock_client = boto3.client(
            service_name="bedrock-runtime",
            region_name=os.getenv("AWS_REGION", "us-east-1")
        )
        
        # Define available tools
        self.tools = {
            "company_research": {
                "description": "Research company information from Wikipedia",
                "parameters": ["company_name"],
                "function": self.research_company_tool
            },
            "leadership_search": {
                "description": "Find CEO, CFO, executives of a specific company",
                "parameters": ["company_name"],
                "function": self.leadership_search_tool
            },
            "person_search": {
                "description": "Search for information about a specific person (biography, career, achievements)",
                "parameters": ["person_name"],
                "function": self.person_search_tool
            },
            "payment_tools": {
                "description": "Get payment tool recommendations for an industry",
                "parameters": ["industry"],
                "function": self.payment_tools_tool
            },
            "payu_docs": {
                "description": "Get PayU documentation for payment solutions",
                "parameters": ["tool_name"],
                "function": self.payu_docs_tool
            }
        }
    
    def invoke_bedrock_model(self, prompt):
        response = self.bedrock_client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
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
    
    def research_company_tool(self, company_name):
        """Tool: Research company information using AI extraction"""
        headers = {'User-Agent': 'CompanyResearchAgent/1.0'}
        
        # Special handling for known companies
        search_terms = [
            f"Tesla,_Inc." if "tesla" in company_name.lower() else f"{company_name}_Inc".replace(" ", "_"),
            f"{company_name}_company".replace(" ", "_"),
            f"PayU" if "payu" in company_name.lower() else company_name.replace(" ", "_")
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
                            if extract and len(extract) > 100:
                                # Use AI to validate and extract company info
                                validation_prompt = f"""
Analyze this text about {company_name}:

"{extract[:1000]}"

Is this about a company? If yes, extract:
1. Founded year (if mentioned)
2. Industry/sector
3. Brief summary (2-3 sentences)

Respond in JSON format:
{{
    "is_company": true/false,
    "founded": "year or null",
    "industry": "industry name",
    "summary": "brief summary"
}}
"""
                                
                                try:
                                    ai_result = self.invoke_bedrock_model(validation_prompt)
                                    # Try to parse JSON response
                                    import json
                                    parsed = json.loads(ai_result)
                                    
                                    if parsed.get("is_company", False):
                                        return {
                                            "summary": parsed.get("summary", extract[:500]),
                                            "founded": parsed.get("founded"),
                                            "industry": parsed.get("industry"),
                                            "source": "Wikipedia (AI processed)",
                                            "status": "success"
                                        }
                                except Exception:
                                    # Fallback to original extract if AI parsing fails
                                    if any(keyword in extract.lower() for keyword in ["company", "founded", "corporation"]):
                                        return {
                                            "summary": extract[:500],
                                            "source": "Wikipedia",
                                            "status": "success"
                                        }
            except Exception:
                continue
        
        return {"summary": f"No detailed information found for {company_name}", "status": "not_found"}
    
    def invoke_bedrock_model(self, prompt):
        """Invoke Bedrock model for AI extraction"""
        try:
            response = self.bedrock_client.invoke_model(
                modelId="anthropic.claude-3-sonnet-20240229-v1:0",
                contentType="application/json",
                accept="application/json",
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 100
                })
            )
            
            result_bytes = response["body"].read()
            result_str = result_bytes.decode("utf-8")
            result_json = json.loads(result_str)
            
            return result_json["content"][0]["text"]
        except Exception:
            return "NOT_FOUND"
    
    def search_with_serp_api(self, query):
        """Search using SERP API for leadership info"""
        serp_api_key = os.getenv("SERP_API_KEY")
        if not serp_api_key:
            return None
            
        url = "https://serpapi.com/search.json"
        params = {
            "engine": "google",
            "q": query,
            "api_key": serp_api_key,
            "num": 5
        }
        
        try:
            resp = requests.get(url, params=params, timeout=10)
            if resp.status_code == 200:
                results = resp.json().get("organic_results", [])
                
                for result in results:
                    snippet = result.get("snippet", "").lower()
                    title = result.get("title", "").lower()
                    
                    # Use AI model to extract CEO name from search results
                    text = f"{title} {snippet}"
                    
                    # Use Claude to extract CEO name
                    extraction_prompt = f"""
Extract the CEO name from this text:

"{text}"

Respond with ONLY the CEO's full name (first and last name) or "NOT_FOUND" if no CEO is mentioned.
Examples:
- "Elon Musk"
- "Satya Nadella" 
- "NOT_FOUND"
"""
                    
                    try:
                        # Call the existing bedrock model method
                        extracted_name = self.invoke_bedrock_model(extraction_prompt).strip()
                        
                        # Validate the extracted name
                        if (extracted_name != "NOT_FOUND" and 
                            len(extracted_name.split()) >= 2 and 
                            len(extracted_name) < 50 and
                            not any(word.lower() in ['not', 'found', 'unknown', 'n/a'] for word in extracted_name.split())):
                            
                            return {
                                "ceo": extracted_name,
                                "source": "Search results (AI extracted)",
                                "url": result.get("link", ""),
                                "status": "success"
                            }
                    except Exception:
                        continue
        except Exception:
            pass
            
        return None
    
    def leadership_search_tool(self, company_name):
        """Tool: Find company leadership"""
        # Try company website first
        website_urls = [
            f"https://www.{company_name.lower()}.com/about",
            f"https://{company_name.lower()}.com/leadership"
        ]
        
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        
        for url in website_urls:
            try:
                resp = requests.get(url, headers=headers, timeout=10)
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.content, 'html.parser')
                    text = soup.get_text()
                    
                    # Use AI to extract CEO from website content
                    if len(text) > 100:  # Only process if there's substantial content
                        extraction_prompt = f"""
Extract the CEO name from this company website content:

"{text[:2000]}"  

Respond with ONLY the CEO's full name (first and last name) or "NOT_FOUND" if no CEO is mentioned.
Examples:
- "Elon Musk"
- "Satya Nadella"
- "NOT_FOUND"
"""
                        
                        try:
                            extracted_name = self.invoke_bedrock_model(extraction_prompt).strip()
                            
                            # Validate the extracted name
                            if (extracted_name != "NOT_FOUND" and 
                                len(extracted_name.split()) >= 2 and 
                                len(extracted_name) < 50 and
                                not any(word.lower() in ['not', 'found', 'unknown', 'n/a', 'optimize', 'payments'] for word in extracted_name.split())):
                                
                                return {
                                    "ceo": extracted_name,
                                    "source": "Company website (AI extracted)",
                                    "status": "success"
                                }
                        except Exception:
                            continue
            except Exception:
                continue
        
        # If website search fails, try SERP API
        search_queries = [
            f"{company_name} CEO current",
            f"{company_name} chief executive officer",
            f"who is CEO of {company_name}"
        ]
        
        for query in search_queries:
            serp_result = self.search_with_serp_api(query)
            if serp_result:
                return serp_result
        
        return {"message": f"Leadership information not found for {company_name}", "status": "not_found"}
    
    def person_search_tool(self, person_name):
        """Tool: Search for information about a specific person"""
        headers = {'User-Agent': 'CompanyResearchAgent/1.0'}
        
        # Try Wikipedia search for the person
        search_terms = [
            person_name.replace(" ", "_"),
            f"{person_name}_(businessman)".replace(" ", "_"),
            f"{person_name}_(CEO)".replace(" ", "_"),
            f"{person_name}_(entrepreneur)".replace(" ", "_")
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
                            if extract and any(keyword in extract.lower() for keyword in ["born", "ceo", "founder", "executive", "businessman", "entrepreneur"]):
                                return {
                                    "name": person_name,
                                    "biography": extract[:800],
                                    "source": "Wikipedia",
                                    "status": "success"
                                }
            except Exception:
                continue
        
        # If Wikipedia fails, try SERP API
        serp_result = self.search_person_with_serp(person_name)
        if serp_result:
            return serp_result
        
        return {"message": f"No information found for {person_name}", "status": "not_found"}
    
    def search_person_with_serp(self, person_name):
        """Search for person info using SERP API"""
        serp_api_key = os.getenv("SERP_API_KEY")
        if not serp_api_key:
            return None
            
        url = "https://serpapi.com/search.json"
        params = {
            "engine": "google",
            "q": f"{person_name} biography CEO founder",
            "api_key": serp_api_key,
            "num": 3
        }
        
        try:
            resp = requests.get(url, params=params, timeout=10)
            if resp.status_code == 200:
                results = resp.json().get("organic_results", [])
                
                for result in results:
                    snippet = result.get("snippet", "")
                    title = result.get("title", "")
                    
                    # Use AI to extract person info
                    text = f"{title} {snippet}"
                    
                    extraction_prompt = f"""
Extract key information about {person_name} from this text:

"{text}"

Respond with a brief summary (2-3 sentences) about who they are, their role, and key achievements. If no relevant information, respond "NOT_FOUND".
"""
                    
                    try:
                        extracted_info = self.invoke_bedrock_model(extraction_prompt).strip()
                        
                        if extracted_info != "NOT_FOUND" and len(extracted_info) > 20:
                            return {
                                "name": person_name,
                                "biography": extracted_info,
                                "source": "Search results (AI extracted)",
                                "url": result.get("link", ""),
                                "status": "success"
                            }
                    except Exception:
                        continue
        except Exception:
            pass
            
        return None
    
    def payment_tools_tool(self, industry):
        """Tool: Get payment tool recommendations"""
        tools_by_industry = {
            "technology": ["Recurring Payments", "WhatsApp Commerce", "EMI", "Offer Engine", "Payment Gateway"],
            "aviation": ["Auth Capture", "WhatsApp Commerce", "Offer Engine", "OTM", "Payment Gateway"],
            "healthcare": ["Recurring Payments", "WhatsApp Commerce", "No Cost EMI", "OTM", "Payment Gateway"],
            "education": ["EMI", "Pay by Link", "Payment Gateway", "Webfront", "QR"],
            "retail": ["Recurring Payments", "WhatsApp Commerce", "EMI", "Offer Engine", "Payment Gateway"]
        }
        
        industry_lower = industry.lower()
        tools = tools_by_industry.get(industry_lower, ["Payment Gateway", "WhatsApp Commerce", "Offer Engine"])
        
        return {
            "industry": industry,
            "recommended_tools": tools,
            "status": "success"
        }
    
    def payu_docs_tool(self, tool_name):
        """Tool: Get PayU documentation"""
        docs = {
            "recurring payments": {
                "description": "Automated subscription billing",
                "endpoint": "https://secure.payu.in/_payment",
                "key_params": ["txnid", "amount", "si"],
                "documentation": "https://docs.payu.in/docs/recurring-payments"
            },
            "payment gateway": {
                "description": "Core payment processing",
                "endpoint": "https://secure.payu.in/_payment",
                "key_params": ["key", "txnid", "amount", "hash"],
                "documentation": "https://docs.payu.in/docs/payment-gateway"
            }
        }
        
        tool_lower = tool_name.lower()
        if tool_lower in docs:
            return {
                "tool": tool_name,
                "details": docs[tool_lower],
                "status": "success"
            }
        
        return {"message": f"Documentation not found for {tool_name}", "status": "not_found"}
    
    def understand_intent_and_call_tool(self, user_input):
        """Use AI to understand intent and call appropriate tool"""
        
        # Create prompt for intent understanding
        tools_description = ""
        for tool_name, tool_info in self.tools.items():
            tools_description += f"- {tool_name}: {tool_info['description']} (params: {tool_info['parameters']})\n"
        
        prompt = f"""
You are an AI assistant that understands user requests and calls appropriate tools.

Available tools:
{tools_description}

User request: "{user_input}"

Analyze the request and respond with ONLY a JSON object in this format:
{{
    "tool": "tool_name",
    "parameters": {{"param1": "value1", "param2": "value2"}},
    "reasoning": "why this tool was chosen"
}}

If no tool matches, use:
{{
    "tool": "none",
    "parameters": {{}},
    "reasoning": "no matching tool found"
}}
"""
        
        # Get AI response
        ai_response = self.invoke_bedrock_model(prompt)
        
        try:
            # Parse AI response
            intent = json.loads(ai_response)
            tool_name = intent.get("tool")
            parameters = intent.get("parameters", {})
            reasoning = intent.get("reasoning", "")
            
            if tool_name == "none":
                return f"I couldn't find a suitable tool for your request. {reasoning}"
            
            if tool_name in self.tools:
                # Call the appropriate tool
                tool_function = self.tools[tool_name]["function"]
                
                # Extract parameters
                if tool_name == "company_research":
                    result = tool_function(parameters.get("company_name", ""))
                elif tool_name == "leadership_search":
                    result = tool_function(parameters.get("company_name", ""))
                elif tool_name == "payment_tools":
                    result = tool_function(parameters.get("industry", ""))
                elif tool_name == "person_search":
                    result = tool_function(parameters.get("person_name", ""))
                elif tool_name == "payu_docs":
                    result = tool_function(parameters.get("tool_name", ""))
                
                # Format response
                response = f"🔧 Tool Used: {tool_name}\n"
                response += f"💭 Reasoning: {reasoning}\n\n"
                response += f"📊 Result:\n{json.dumps(result, indent=2)}"
                
                return response
            else:
                return f"Tool '{tool_name}' not found."
                
        except json.JSONDecodeError:
            return f"Error parsing AI response: {ai_response}"
        except Exception as e:
            return f"Error executing tool: {str(e)}"
    
    def chat(self):
        print("🤖 Tool-Based AI Agent")
        print("I can understand your requests and call appropriate tools!")
        print("Available capabilities:")
        for tool_name, tool_info in self.tools.items():
            print(f"  • {tool_name}: {tool_info['description']}")
        print("\nType 'quit' to exit.\n")
        
        while True:
            user_input = input("You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("Agent: Goodbye! 👋")
                break
            
            if not user_input:
                continue
            
            try:
                response = self.understand_intent_and_call_tool(user_input)
                print(f"Agent: {response}\n")
            except Exception as e:
                print(f"Agent: Error: {str(e)}\n")

if __name__ == "__main__":
    agent = ToolBasedAgent()
    agent.chat()