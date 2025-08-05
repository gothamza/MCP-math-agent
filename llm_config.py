# LLM Configuration File
# Set your preferred LLM here

# Available options:
# - "github" (GitHub Copilot)
# - "groq" (Groq - fast inference)
# - "anthropic" (Claude)
# - "google" (Gemini)
# - "openrouter" (OpenRouter - multiple models)

PREFERRED_LLM = "openrouter"  # Changed to test OpenRouter

# LLM-specific configurations
LLM_CONFIGS = {
    "github": {
        "name": "GitHub Copilot",
        "model": "openai/gpt-4.1",
        "base_url": "https://models.github.ai/inference",
        "env_key": "GITHUB_TOKEN"
    },
    "groq": {
        "name": "Groq",
        "model": "qwen/qwen3-32b",
        "env_key": "GROQ_API_KEY"
    },
    "anthropic": {
        "name": "Anthropic Claude",
        "model": "claude-3-5-sonnet-20241022",
        "env_key": "ANTHROPIC_API_KEY"
    },
    "google": {
        "name": "Google Gemini",
        "model": "gemini-1.5-pro",
        "env_key": "GOOGLE_API_KEY"
    },
    "openrouter": {
        "name": "OpenRouter",
        "model": "deepseek/deepseek-chat-v3-0324:free",
        "base_url": "https://openrouter.ai/api/v1",
        "env_key": "OPEN_ROUTER"
    }
} 