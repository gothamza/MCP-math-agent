# LLM Compatibility Guide

## 🤖 **Agent Creation Functions by LLM Provider**

| LLM Provider | Function Calling Support | Recommended Agent Creation | Notes |
|--------------|-------------------------|---------------------------|-------|
| **OpenAI/GitHub** | ✅ Full support | `create_openai_functions_agent` | Best function calling |
| **OpenRouter** | ✅ Full support | `create_openai_functions_agent` | OpenAI-compatible |
| **Groq** | ❌ Limited | `create_structured_chat_agent` | May not work reliably |
| **Anthropic Claude** | ❌ Different format | `create_structured_chat_agent` | Uses different approach |
| **Google Gemini** | ❌ Limited | `create_structured_chat_agent` | May have issues |

## 🔧 **Why `create_openai_functions_agent` Doesn't Work with All LLMs**

### **1. Function Calling Standards**
- **OpenAI**: Native function calling support
- **Groq**: Limited function calling, may not work properly
- **Claude**: Different function calling format
- **Gemini**: Limited function calling support

### **2. API Differences**
```python
# OpenAI-compatible (works with function calling)
create_openai_functions_agent(llm, tools, prompt)

# Universal approach (works with most LLMs)
create_structured_chat_agent(llm, tools, prompt)
```

## 📊 **Performance Comparison**

| Approach | Function Calling | Intermediate Steps | Reliability |
|----------|------------------|-------------------|-------------|
| `create_openai_functions_agent` | ✅ Excellent | ✅ Full support | ✅ High |
| `create_structured_chat_agent` | ⚠️ Limited | ✅ Full support | ⚠️ Variable |
| `create_react_agent` | ❌ None | ❌ Limited | ✅ High |

## 🎯 **Recommendations**

### **For Best Function Calling:**
- Use **GitHub Copilot** or **OpenRouter**
- Use `create_openai_functions_agent`

### **For Universal Compatibility:**
- Use `create_structured_chat_agent`
- Works with most LLMs but less reliable function calling

### **For Groq Specifically:**
- Use `create_structured_chat_agent`
- May need to handle function calling manually 