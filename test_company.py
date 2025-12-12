from agent import CompanyResearchAgent

agent = CompanyResearchAgent()

# Test company research
print("=== Testing Company Research ===")
response = agent.process_query("tell me about Tesla")
print(response)
print("\n" + "="*50 + "\n")

response = agent.process_query("research PayU")
print(response)