#!/usr/bin/env python3
from agent import CompanyResearchAgent

def test_agent():
    agent = CompanyResearchAgent()
    
    # Test documentation query
    print("Testing documentation query...")
    response = agent.process_query("recurring payments documentation")
    print(f"Response: {response}\n")
    
    # Test company research
    print("Testing company research...")
    response = agent.process_query("tell me about Tesla")
    print(f"Response: {response}\n")

if __name__ == "__main__":
    test_agent()