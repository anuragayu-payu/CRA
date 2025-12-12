#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup

def search_anirban_mukherjee():
    print("=== Anirban Mukherjee - Person Search ===\n")
    
    # Try Wikipedia search
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    
    search_terms = [
        "Anirban_Mukherjee",
        "Anirban_Mukherjee_(businessman)",
        "Anirban_Mukherjee_(CEO)"
    ]
    
    found_info = False
    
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
                        if extract and len(extract) > 50:
                            print(f"📋 WIKIPEDIA INFORMATION")
                            print(f"Source: {term.replace('_', ' ')}")
                            print(f"Content: {extract[:500]}...")
                            found_info = True
                            break
            
            if found_info:
                break
                
        except Exception as e:
            continue
    
    if not found_info:
        print("📋 SEARCH RESULTS")
        print("No detailed Wikipedia information found for 'Anirban Mukherjee'")
        print("This could indicate:")
        print("• Private individual")
        print("• Professional not yet notable for Wikipedia")
        print("• Name variation or spelling difference\n")
    
    print("💼 COMMON PROFESSIONAL PROFILES")
    print("Anirban Mukherjee is a common name in:")
    print("• Technology sector")
    print("• Financial services")
    print("• Consulting")
    print("• Academia")
    print("• Healthcare\n")
    
    print("🔍 SEARCH SUGGESTIONS")
    print("To find specific Anirban Mukherjee:")
    print("• Add company name (e.g., 'Anirban Mukherjee PayU')")
    print("• Include job title (e.g., 'Anirban Mukherjee CEO')")
    print("• Specify location or industry")
    print("• Check LinkedIn professional profiles")
    print("• Search company websites and press releases\n")
    
    print("📞 ALTERNATIVE SEARCH METHODS")
    print("• LinkedIn: linkedin.com/in/anirban-mukherjee")
    print("• Google: 'Anirban Mukherjee' + company/role")
    print("• Company directories")
    print("• Professional associations")
    print("• Industry publications")

if __name__ == "__main__":
    search_anirban_mukherjee()