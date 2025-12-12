#!/usr/bin/env python3
from tool_agent import ToolBasedAgent

# Test the leadership search tool directly
agent = ToolBasedAgent()

print("🔍 Testing Leadership Search Tool Directly")
result = agent.leadership_search_tool("Tesla")
print("Result:", result)

print("\n🔍 Testing SERP API Method Directly")
serp_result = agent.search_with_serp_api("Tesla CEO current")
print("SERP Result:", serp_result)