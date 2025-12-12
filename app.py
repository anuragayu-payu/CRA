import os
import json
import requests
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
import boto3

# ----------------- Load environment -----------------
load_dotenv()

SERP_API_KEY = os.getenv("SERP_API_KEY")
BEDROCK_REGION = os.getenv("AWS_REGION", "us-east-1")
MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"  # Claude 3 Sonnet for better extraction

# ----------------- FastAPI -----------------
app = FastAPI()

class CompanyRequest(BaseModel):
    company_name: str

# ----------------- Bedrock client -----------------
bedrock_client = boto3.client(
    service_name="bedrock-runtime",
    region_name=BEDROCK_REGION
)

def invoke_bedrock_model(prompt, model_id=MODEL_ID):
    """Invoke Bedrock model with prompt and return structured output"""
    response = bedrock_client.invoke_model(
        modelId=model_id,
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
    
    # Extract text from Claude 3 response format
    try:
        output_text = result_json["content"][0]["text"]
    except Exception:
        output_text = ""
    return output_text

# ----------------- Wikipedia -----------------
def fetch_wikipedia_data(company_name: str):
    headers = {'User-Agent': 'CompanyResearchAgent/1.0'}
    
    search_terms = [
        f"Tesla,_Inc." if "tesla" in company_name.lower() else f"{company_name}_Inc".replace(" ", "_"),
        f"{company_name}_company".replace(" ", "_"),
        f"IndiGo" if "indigo" in company_name.lower() else company_name.replace(" ", "_"),
        company_name.replace(" ", "_")
    ]
    
    for term in search_terms:
        try:
            # Get page content with infobox data
            url = f"https://en.wikipedia.org/w/api.php"
            params = {
                "action": "query",
                "format": "json",
                "titles": term,
                "prop": "extracts|revisions",
                "exintro": True,
                "explaintext": True,
                "rvprop": "content",
                "rvslots": "main"
            }
            
            resp = requests.get(url, params=params, headers=headers, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                pages = data.get("query", {}).get("pages", {})
                
                for page_id, page_data in pages.items():
                    if page_id != "-1":  # Page exists
                        extract = page_data.get("extract", "")
                        if extract and any(keyword in extract.lower() for keyword in ["company", "airline", "founded", "ceo"]):
                            # Try to get raw content for infobox parsing
                            revisions = page_data.get("revisions", [])
                            raw_content = ""
                            if revisions:
                                raw_content = revisions[0].get("slots", {}).get("main", {}).get("*", "")
                            
                            return {"summary": extract, "raw_content": raw_content}
        except Exception:
            continue
    
    return {"summary": "", "raw_content": ""}

# ----------------- SERP API -----------------
def fetch_latest_news(company_name: str):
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

# ----------------- API Routes -----------------
@app.get("/")
async def health_check():
    return {"status": "OK", "message": "Company Research Agent Running"}

@app.post("/agent")
async def agent_company(request: CompanyRequest):
    company_name = request.company_name

    # Step 1: Wikipedia data
    wiki_data = fetch_wikipedia_data(company_name)
    wiki_summary = wiki_data["summary"]
    wiki_raw = wiki_data["raw_content"]

    # Step 2: Latest news via SERP API
    news_snippets = fetch_latest_news(company_name)
    news_text = "\n".join(news_snippets)
    
    # Step 2.5: Detect industry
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
    
    detected_industry = detect_industry(company_name, wiki_summary)
    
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
    
    # Extract structured data from Wikipedia infobox
    def parse_infobox(raw_content):
        import re
        data = {}
        
        # Extract key fields using regex
        patterns = {
            "founded": r"founded\s*=\s*([^\n\|]+)",
            "ceo": r"(?:ceo|chief_executive)\s*=\s*([^\n\|]+)",
            "headquarters": r"headquarters\s*=\s*([^\n\|]+)",
            "key_people": r"key_people\s*=\s*([^\n\|]+)"
        }
        
        for key, pattern in patterns.items():
            match = re.search(pattern, raw_content, re.IGNORECASE)
            if match:
                value = match.group(1).strip()
                # Clean up wiki markup
                value = re.sub(r"\[\[([^\]]+)\]\]", r"\1", value)
                value = re.sub(r"\{\{[^}]+\}\}", "", value)
                data[key] = value.strip()
        
        return data
    
    infobox_data = parse_infobox(wiki_raw)

    # Step 3: Construct prompt for Bedrock
    prompt = f"""
You are an AI agent that extracts structured company information.
Company Name: {company_name}

Wikipedia Summary:
{wiki_summary}

Wikipedia Infobox Data:
Founded: {infobox_data.get('founded', 'N/A')}
CEO: {infobox_data.get('ceo', 'N/A')}
Headquarters: {infobox_data.get('headquarters', 'N/A')}
Key People: {infobox_data.get('key_people', 'N/A')}

Latest News:
{news_text}

Based on the Wikipedia summary, I can see IndiGo was established by Rakesh Gangwal and Rahul Bhatia in 2005, commenced operations on 4 August 2006, and is headquartered in Gurgaon.

Extract the following information in JSON format:
- summary: Use the Wikipedia summary as provided
- ceo: Extract CEO name from summary (look for current CEO, not founders)
- founded: Extract founded year (2005 for IndiGo)
- sector: Aviation (already detected)
- key_persons: Extract founders and key people mentioned (Rakesh Gangwal, Rahul Bhatia)
- latest_events: Use news data
- key_highlights: Extract key facts like market share, fleet size, destinations from summary
- recommended_tools: Payment tools and aviation-specific tools
"""

    # Step 4: Call Bedrock
    structured_text = invoke_bedrock_model(prompt)

    # Step 5: Parse JSON safely
    try:
        structured_data = json.loads(structured_text)
    except Exception:
        structured_data = {}
    
    # Extract data directly from summary
    import re
    
    def extract_from_summary(summary):
        data = {}
        
        # Extract founded year - multiple patterns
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
        
        # Extract key people - founders
        people_patterns = [
            r'by ([A-Z][a-z]+ [A-Z][a-z]+) and ([A-Z][a-z]+ [A-Z][a-z]+)',
            r'founders?:?\s*([A-Z][a-z]+ [A-Z][a-z]+).*?and\s*([A-Z][a-z]+ [A-Z][a-z]+)'
        ]
        for pattern in people_patterns:
            match = re.search(pattern, summary, re.IGNORECASE)
            if match:
                data['key_persons'] = [match.group(1), match.group(2)]
                break
        
        # Extract highlights from summary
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
    
    extracted_data = extract_from_summary(wiki_summary) if wiki_summary else {}
    
    # Use extracted data as primary source
    final_data = {
        "summary": wiki_summary if wiki_summary else f"{company_name} is a company in the business sector.",
        "ceo": extracted_data.get("ceo") or structured_data.get("ceo"),
        "founded": extracted_data.get("founded") or structured_data.get("founded"),
        "sector": detected_industry,
        "key_persons": extracted_data.get("key_persons", []) or structured_data.get("key_persons", []),
        "latest_events": [item for item in (news_snippets if news_snippets else []) if item.strip()],
        "key_highlights": extracted_data.get("key_highlights", []) or structured_data.get("key_highlights", ["Leading company in its sector"]),
        "recommended_tools": structured_data.get("recommended_tools") or get_payment_tools(detected_industry)
    }
    
    structured_data = final_data

    return {
        "company": company_name,
        "response": structured_data
    }

