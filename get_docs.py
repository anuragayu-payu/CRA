#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup

def get_recurring_payments_docs():
    urls = [
        "https://docs.payu.in/docs/recurring-payments",
        "https://docs.payu.in/recurring-payments", 
        "https://payu.in/docs/recurring-payments",
        "https://docs.payu.in/"
    ]
    
    for url in urls:
        print(f"Trying: {url}")
        
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                print(f"Success! Found content at: {url}")
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract all text content
                content = soup.get_text()
                
                # Clean up the content
                lines = [line.strip() for line in content.split('\n') if line.strip()]
                
                print("=== PayU Documentation ===\n")
                
                # Print first 30 lines of meaningful content
                for i, line in enumerate(lines[:30]):
                    if len(line) > 10:  # Skip very short lines
                        print(f"{line}\n")
                
                print(f"\nFull documentation available at: {url}")
                return  # Exit after first successful fetch
                
            else:
                print(f"Failed: {response.status_code}")
                
        except Exception as e:
            print(f"Error: {str(e)}")
    
    print("\nAll URLs failed. PayU documentation may have moved or be unavailable.")
    print("\nRecurring Payments Overview:")
    print("Recurring payments allow merchants to automatically charge customers at regular intervals.")
    print("Common use cases: subscriptions, memberships, installments, utility bills.")
    print("Benefits: automated billing, improved cash flow, reduced manual effort.")

if __name__ == "__main__":
    get_recurring_payments_docs()