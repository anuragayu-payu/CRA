from agent_fixed import CompanyResearchAgent

agent = CompanyResearchAgent()

# Test with a simple known case
print("=== Testing Simple Leadership Search ===")
response = agent.process_query("who is the CEO of Apple")
print(response)