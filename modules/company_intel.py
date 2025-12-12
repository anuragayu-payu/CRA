import os, requests

SERP_KEY = os.getenv("SERP_API_KEY")

def fetch_wikipedia(company):
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{company.replace(' ', '_')}"
    r = requests.get(url, timeout=5)
    
    if r.status_code != 200:
        return None
    
    data = r.json()
    return {
        "summary": data.get("extract"),
        "title": data.get("title")
    }

def fetch_serp(company):
    if SERP_KEY is None:
        return {}

    url = f"https://serpapi.com/search.json?q={company}+company&api_key={SERP_KEY}"
    r = requests.get(url, timeout=8)
    data = r.json()

    kg = data.get("knowledge_graph", {})

    return {
        "summary": kg.get("description") or "",
        "sector": kg.get("industry"),
        "ceo": kg.get("ceo"),
        "founded": kg.get("founded")
    }

def get_company_intel(company):
    wikipedia = fetch_wikipedia(company)
    serp = fetch_serp(company)

    summary = serp.get("summary") or (wikipedia.get("summary") if wikipedia else "")

    return {
        "summary": summary,
        "sector": serp.get("sector") or "",
        "ceo": serp.get("ceo"),
        "founded": serp.get("founded")
    }

