# 🤖 MCP Math Agent with Multi-LLM Support

A powerful AI agent that connects to MCP (Model Context Protocol) math tools and supports multiple LLM providers including GitHub Copilot, Groq, Anthropic Claude, Google Gemini, and OpenRouter.

## 🚀 Features

- **Multi-LLM Support**: Works with GitHub Copilot, Groq, Claude, Gemini, and OpenRouter
- **MCP Integration**: Connects to FastMCP math server for tool execution
- **Intermediate Steps**: Shows detailed reasoning process with tool calls and parameters
- **AgentExecutor**: Uses LangChain's AgentExecutor for better control and debugging
- **Smart Agent Selection**: Automatically chooses the right agent creation method for each LLM
- **Formatted Output**: Beautiful formatted responses with `<think>` tags and step-by-step reasoning

## 📁 Project Structure

```
NotBooks/
├── client.py                 # Main client with multi-LLM support
├── math_server.py            # FastMCP math server (add/multiply tools)
├── mcp_with_openai_fixed.py # LangGraph integration with OpenAI
├── llm_config.py            # LLM configuration and selection
├── requirements.txt          # Python dependencies
├── llm_compatibility.md     # LLM compatibility guide
├── testmcp.ipynb           # Jupyter notebook for testing
└── nootbook/               # Additional notebook files
```

## 🛠️ Installation

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd NotBooks
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up environment variables
Create a `.env` file in the project root:
```env
# GitHub Copilot
GITHUB_TOKEN=your_github_token

# Groq
GROQ_API_KEY=your_groq_api_key

# Anthropic Claude
ANTHROPIC_API_KEY=your_anthropic_api_key

# Google Gemini
GOOGLE_API_KEY=your_google_api_key

# OpenRouter
OPEN_ROUTER=your_openrouter_api_key
```

## 🚀 Quick Start

### 1. Start the Math Server
```bash
python math_server.py
```
The server will start on `http://localhost:8000/sse/`

### 2. Run the Client
```bash
python client.py
```

### 3. Test with Different LLMs
Edit `llm_config.py` to switch between LLM providers:
```python
PREFERRED_LLM = "github"      # GitHub Copilot
PREFERRED_LLM = "groq"        # Groq (fast)
PREFERRED_LLM = "anthropic"   # Claude
PREFERRED_LLM = "google"      # Gemini
PREFERRED_LLM = "openrouter"  # OpenRouter
```

## 📊 Supported LLM Providers

| Provider | Function Calling | Agent Type | Best For |
|----------|------------------|------------|----------|
| **GitHub Copilot** | ✅ Full | `create_openai_functions_agent` | Best function calling |
| **OpenRouter** | ✅ Full | `create_openai_functions_agent` | Multiple models |
| **Groq** | ⚠️ Limited | `create_structured_chat_agent` | Fast inference |
| **Anthropic Claude** | ❌ Different | `create_structured_chat_agent` | Excellent reasoning |
| **Google Gemini** | ❌ Limited | `create_structured_chat_agent` | Cost-effective |

## 🔧 Configuration

### LLM Configuration (`llm_config.py`)
```python
PREFERRED_LLM = "github"  # Change this to switch LLMs

LLM_CONFIGS = {
    "github": {
        "name": "GitHub Copilot",
        "model": "openai/gpt-4.1",
        "base_url": "https://models.github.ai/inference",
        "env_key": "GITHUB_TOKEN"
    },
    # ... other configurations
}
```

### MCP Server Configuration
- **URL**: `http://localhost:8000/sse`
- **Tools**: `add`, `multiply`
- **Transport**: SSE (Server-Sent Events)

## 📝 Usage Examples

### Basic Math Operations
```python
# The agent will automatically:
# 1. Break down complex problems
# 2. Use appropriate tools
# 3. Show intermediate steps
# 4. Provide formatted output

response = await agent_executor.ainvoke({
    "input": "What's (3 + 5) x 12?"
})
```

### Example Output
```
=== Formatted Response ===
<think>
Invoking: `add` with `{'a': 3, 'b': 5}`
Invoking: `multiply` with `{'a': 8, 'b': 12}`
</think>

**Tool Calls and Results:**
**Step 1:**
**Tool Call:** `add`
**Parameters:**
```json
{
  "a": 3,
  "b": 5
}
```
**Observation:** `8`

**Step 2:**
**Tool Call:** `multiply`
**Parameters:**
```json
{
  "a": 8,
  "b": 12
}
```
**Observation:** `96`

**Final Answer:** (3 + 5) × 12 = 96
```

## 🔍 Troubleshooting

### Common Issues

1. **"No module named 'fastmcp'"**
   ```bash
   pip install fastmcp
   ```

2. **"String tool inputs are not allowed"**
   - Use GitHub/OpenRouter models for best function calling
   - Or use `create_structured_chat_agent` for other models

3. **"Missing variables {'tool_names', 'tools'}"**
   - The code automatically handles this based on LLM type
   - Check your `llm_config.py` settings

4. **Port already in use**
   ```bash
   # Kill existing process or change port in math_server.py
   netstat -ano | findstr :8000
   ```

### Debug Mode
Set `verbose=True` in AgentExecutor to see detailed logs:
```python
agent_executor = AgentExecutor(
    agent=agent, 
    tools=tools, 
    verbose=True,  # Enable debug output
    handle_parsing_errors=True,
    max_iterations=10,
    return_intermediate_steps=True
)
```

## 🧪 Testing

### Run the Math Server
```bash
python math_server.py
```

### Test the Client
```bash
python client.py
```

### Test in Jupyter
```bash
jupyter notebook testmcp.ipynb
```

## 📚 API Reference

### Agent Creation Functions
- `create_openai_functions_agent()`: Best for GitHub/OpenRouter
- `create_structured_chat_agent()`: Universal compatibility
- `create_react_agent()`: LangGraph integration

### MCP Tools
- `add(a: int, b: int)`: Adds two numbers
- `multiply(a: int, b: int)`: Multiplies two numbers

### Response Format
```python
{
    "output": "Final answer",
    "intermediate_steps": [
        (action, observation),
        # ... more steps
    ]
}
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **LangChain**: For the agent framework
- **FastMCP**: For the MCP server implementation
- **OpenAI/GitHub**: For the powerful LLM models
- **MCP Protocol**: For the tool integration standard

## 📞 Support

If you encounter any issues:
1. Check the troubleshooting section
2. Review the logs with `verbose=True`
3. Open an issue on GitHub
4. Check the `llm_compatibility.md` file

---

**Happy coding! 🚀** 