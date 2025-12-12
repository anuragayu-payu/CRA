#!/usr/bin/env python3
from tool_agent import ToolBasedAgent

agent = ToolBasedAgent()

print("🔍 Testing PayU CEO Search")
result = agent.leadership_search_tool("PayU")
print("Result:", result)