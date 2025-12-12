def classify_sector(text):
    if not text:
        return "General Business"

    text = text.lower()

    if any(x in text for x in ["school", "education", "learning"]):
        return "Education"
    if any(x in text for x in ["airline", "aviation", "airways"]):
        return "Aviation"
    if any(x in text for x in ["e-commerce", "shop", "retail", "marketplace"]):
        return "Retail / E-commerce"
    if any(x in text for x in ["payment", "fintech", "bank"]):
        return "FinTech"
    if any(x in text for x in ["software", "technology", "saas"]):
        return "Technology"

    return "General Business"

