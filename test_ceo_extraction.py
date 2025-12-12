#!/usr/bin/env python3
import json
import boto3
import os
from dotenv import load_dotenv

load_dotenv()

def test_ai_extraction():
    # Test AI extraction directly
    bedrock_client = boto3.client(
        service_name="bedrock-runtime",
        region_name=os.getenv("AWS_REGION", "us-east-1")
    )
    
    # Sample text that mentions Tesla CEO
    test_text = "Elon Musk is the CEO and product architect of Tesla, Inc. He leads the company's vision for sustainable transport."
    
    extraction_prompt = f"""
Extract the CEO name from this text about Tesla:

"{test_text}"

Respond with ONLY the CEO's full name (first and last name) or "NOT_FOUND" if no CEO is mentioned.
Examples:
- "Elon Musk"
- "Satya Nadella" 
- "NOT_FOUND"
"""
    
    try:
        response = bedrock_client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "messages": [{"role": "user", "content": extraction_prompt}],
                "max_tokens": 100
            })
        )
        
        result_bytes = response["body"].read()
        result_str = result_bytes.decode("utf-8")
        result_json = json.loads(result_str)
        
        extracted_name = result_json["content"][0]["text"].strip()
        print(f"✅ AI Extraction Test:")
        print(f"Input: {test_text}")
        print(f"Extracted CEO: {extracted_name}")
        
        return extracted_name
        
    except Exception as e:
        print(f"❌ AI Extraction Failed: {str(e)}")
        return None

def test_serp_api():
    # Test SERP API
    serp_api_key = os.getenv("SERP_API_KEY")
    if not serp_api_key:
        print("❌ SERP API Key not found")
        return None
    
    import requests
    
    url = "https://serpapi.com/search.json"
    params = {
        "engine": "google",
        "q": "Tesla CEO current",
        "api_key": serp_api_key,
        "num": 3
    }
    
    try:
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code == 200:
            results = resp.json().get("organic_results", [])
            print(f"✅ SERP API Test:")
            print(f"Found {len(results)} results")
            
            for i, result in enumerate(results[:2]):
                title = result.get("title", "")
                snippet = result.get("snippet", "")
                print(f"Result {i+1}:")
                print(f"  Title: {title}")
                print(f"  Snippet: {snippet[:100]}...")
            
            return results
        else:
            print(f"❌ SERP API Failed: Status {resp.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ SERP API Error: {str(e)}")
        return None

if __name__ == "__main__":
    print("🧪 Testing CEO Extraction Components\n")
    
    # Test AI extraction
    ai_result = test_ai_extraction()
    print()
    
    # Test SERP API
    serp_result = test_serp_api()
    print()
    
    if ai_result and serp_result:
        print("✅ Both components working - CEO extraction should work!")
    else:
        print("❌ Some components failed - check configuration")