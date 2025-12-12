SECTOR_TOOLS = {
    "Retail / E-commerce": [
        {
            "tool": "PayU Payment Gateway",
            "docs": "https://docs.payu.in/",
            "description": "Accept UPI, cards, netbanking and wallets."
        }
    ],
    "FinTech": [
        {
            "tool": "PayU UPI API",
            "docs": "https://docs.payu.in/docs/collect-payments-with-upi-seamless",
            "description": "UPI payments, refunds, recurring billing."
        }
    ],
    "Education": [
        {
            "tool": "Moodle LMS",
            "docs": "https://moodle.org/",
            "description": "Online learning management platform."
        }
    ],
    "Aviation": [
        {
            "tool": "Amadeus API",
            "docs": "https://developers.amadeus.com/",
            "description": "Flight booking, ticket pricing, travel APIs."
        }
    ],
    "Technology": [
        {
            "tool": "GitHub API",
            "docs": "https://docs.github.com/en/rest",
            "description": "Automation, CI/CD, development tools."
        }
    ]
}

def recommend_tools(sector):
    for key in SECTOR_TOOLS:
        if key.lower() in sector.lower():
            return SECTOR_TOOLS[key]
    return []

