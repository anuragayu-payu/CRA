# Company Research Agent - Flow Document

## 🏗️ System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   User Input    │───▶│  Intent AI      │───▶│  Tool Router    │
│                 │    │  (Claude 3)     │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                        │
                       ┌────────────────────────────────┼────────────────────────────────┐
                       │                                │                                │
                       ▼                                ▼                                ▼
            ┌─────────────────┐              ┌─────────────────┐              ┌─────────────────┐
            │ Company Research│              │Leadership Search│              │  Person Search  │
            │     Tool        │              │      Tool       │              │      Tool       │
            └─────────────────┘              └─────────────────┘              └─────────────────┘
                       │                                │                                │
                       ▼                                ▼                                ▼
            ┌─────────────────┐              ┌─────────────────┐              ┌─────────────────┐
            │   Wikipedia     │              │ Company Website │              │   Wikipedia     │
            │   SERP API      │              │   SERP API      │              │   SERP API      │
            │   AI Extract    │              │   AI Extract    │              │   AI Extract    │
            └─────────────────┘              └─────────────────┘              └─────────────────┘
                       │                                │                                │
                       └────────────────────────────────┼────────────────────────────────┘
                                                        │
                                                        ▼
                                              ┌─────────────────┐
                                              │ Structured JSON │
                                              │    Response     │
                                              └─────────────────┘
```

## 🔄 Request Flow

### 1. User Input Processing
```
User Query ──▶ Intent Analysis (AI) ──▶ Tool Selection ──▶ Parameter Extraction
```

**Examples:**
- "Tell me about Tesla" → `company_research` tool
- "Who is CEO of PayU?" → `leadership_search` tool  
- "Tell me about Elon Musk" → `person_search` tool

### 2. Tool Execution Flow

#### Company Research Tool
```
Company Name ──▶ Wikipedia Search ──▶ AI Validation ──▶ Industry Detection ──▶ Payment Tools
     │                    │                 │                    │                  │
     │                    ▼                 ▼                    ▼                  ▼
     └──▶ SERP Fallback ──▶ AI Extract ──▶ JSON Format ──▶ Sector Match ──▶ Tool Mapping
```

#### Leadership Search Tool
```
Company Name ──▶ Website Crawl ──▶ AI Extract CEO ──▶ Validation ──▶ Success/Fallback
     │                   │              │             │              │
     │                   ▼              ▼             ▼              ▼
     └──▶ SERP Search ──▶ AI Parse ──▶ Name Check ──▶ Quality Filter ──▶ JSON Response
```

#### Person Search Tool
```
Person Name ──▶ Wikipedia Search ──▶ Biography Extract ──▶ AI Summary ──▶ Structured Data
     │                  │                   │               │              │
     │                  ▼                   ▼               ▼              ▼
     └──▶ SERP Fallback ──▶ Content Parse ──▶ Key Info ──▶ Validation ──▶ JSON Format
```

## 🧠 AI Processing Pipeline

### Intent Understanding
```
User Query ──▶ Context Analysis ──▶ Tool Mapping ──▶ Parameter Extraction
     │              │                    │               │
     │              ▼                    ▼               ▼
     └──▶ Pattern Match ──▶ Confidence Score ──▶ Best Tool Selection
```

### Data Extraction
```
Raw Content ──▶ AI Prompt ──▶ Structured Extract ──▶ Validation ──▶ Clean Output
     │             │              │                   │             │
     │             ▼              ▼                   ▼             ▼
     └──▶ Context Window ──▶ JSON Format ──▶ Quality Check ──▶ Error Handling
```

## 📊 Data Sources & Fallbacks

### Primary Sources
1. **Wikipedia API** - Company/person information
2. **Company Websites** - Leadership data
3. **SERP API** - Real-time search results

### Fallback Chain
```
Wikipedia ──▶ Company Website ──▶ SERP API ──▶ Default Response
    │              │                │              │
    ▼              ▼                ▼              ▼
Success ──▶ Try Next Source ──▶ AI Extract ──▶ "Not Found"
```

## 🔧 Tool Selection Logic

### Decision Tree
```
User Input
    │
    ├─ Contains "CEO/CFO/leadership" + Company? ──▶ leadership_search
    │
    ├─ Person name only? ──▶ person_search  
    │
    ├─ Company + "about/details/info"? ──▶ company_research
    │
    ├─ "payment tools" + industry? ──▶ payment_tools
    │
    └─ "docs/documentation" + tool? ──▶ payu_docs
```

## 🚀 Deployment Flow

### Local Development
```
Code ──▶ Test ──▶ Debug ──▶ Validate ──▶ Ready for Deploy
```

### AWS Lambda Deployment
```
Source Code ──▶ Package Dependencies ──▶ Create ZIP ──▶ Upload Lambda ──▶ Configure IAM ──▶ Test Function
```

### Usage Flow
```
HTTP Request ──▶ Lambda Handler ──▶ Tool Agent ──▶ AI Processing ──▶ JSON Response ──▶ Client
```

## 📈 Performance Optimization

### Caching Strategy
```
Request ──▶ Cache Check ──▶ Hit? ──▶ Return Cached ──▶ Response
    │           │           │
    │           │           └─ Miss ──▶ Process ──▶ Cache Result ──▶ Response
    │           │
    └───────────┘
```

### Error Handling
```
Tool Execution ──▶ Success? ──▶ Return Result
       │              │
       │              └─ Failure ──▶ Try Fallback ──▶ Success? ──▶ Return Result
       │                                │              │
       └──────────────────────────────────────────────└─ Failure ──▶ Default Response
```

## 🔄 Integration Patterns

### FastAPI Integration
```
HTTP Request ──▶ FastAPI Router ──▶ Agent Processing ──▶ JSON Response
```

### MCP Server Integration  
```
MCP Client ──▶ Tool Discovery ──▶ Tool Invocation ──▶ Structured Response
```

### Direct Python Usage
```
Python Import ──▶ Agent Instance ──▶ Method Call ──▶ Python Object
```

## 📋 Response Format

### Standard Response Structure
```json
{
  "tool": "tool_name",
  "reasoning": "why this tool was chosen", 
  "result": {
    "status": "success|not_found|error",
    "data": { /* tool-specific data */ },
    "source": "Wikipedia|Company website|Search results"
  }
}
```

### Error Response Structure
```json
{
  "error": "error_message",
  "tool": "attempted_tool",
  "fallback_attempted": true|false
}
```

## 🎯 Success Metrics

- **Accuracy**: AI extraction quality vs regex patterns
- **Coverage**: Data found vs not found ratio  
- **Performance**: Response time < 10 seconds
- **Reliability**: Fallback success rate
- **Cost**: AWS usage optimization

This flow ensures reliable, scalable, and maintainable company research capabilities with multiple deployment options and robust error handling.