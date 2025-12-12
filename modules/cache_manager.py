import json, os

CACHE_FILE = "cache.json"

def load_cache():
    if not os.path.exists(CACHE_FILE):
        return {}
    with open(CACHE_FILE, "r") as f:
        return json.load(f)

def save_cache(cache):
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f, indent=2)

def get_cached(company):
    cache = load_cache()
    return cache.get(company.lower())

def set_cache(company, data):
    cache = load_cache()
    cache[company.lower()] = data
    save_cache(cache)

