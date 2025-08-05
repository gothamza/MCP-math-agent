import os
import asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv
import json
from langchain.agents import AgentExecutor, create_openai_functions_agent, create_structured_chat_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_groq import ChatGroq
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from llm_config import PREFERRED_LLM, LLM_CONFIGS


load_dotenv()  # Load environment variables from .env file

# Define the URL of your MCP SSE server
MCP_SSE_URL = "http://localhost:8000/sse"  # Replace with your server's URL

def get_llm(choice):
    """Get the LLM based on the choice"""
    config = LLM_CONFIGS.get(choice)
    if not config:
        raise ValueError(f"Unknown LLM choice: {choice}")
    
    api_key = os.getenv(config["env_key"])
    if not api_key:
        raise ValueError(f"Please set the {config['env_key']} environment variable for {config['name']}")
    
    if choice == "github":
        return ChatOpenAI(
            base_url=config["base_url"], 
            model=config["model"], 
            openai_api_key=api_key
        )
    elif choice == "groq":
        return ChatGroq(
            groq_api_key=api_key, 
            model_name=config["model"]
        )
    elif choice == "anthropic":
        return ChatAnthropic(
            anthropic_api_key=api_key,
            model=config["model"]
        )
    elif choice == "google":
        return ChatGoogleGenerativeAI(
            google_api_key=api_key,
            model=config["model"]
        )
    elif choice == "openrouter":
        return ChatOpenAI(
            base_url=config["base_url"],
            model=config["model"],
            openai_api_key=api_key
        )
    else:
        raise ValueError(f"Unknown LLM choice: {choice}")

def create_agent_for_llm(llm, tools, choice):
    """Create the appropriate agent based on LLM choice"""
    
    if choice in ["github", "openrouter"]:
        # OpenAI-compatible models - use function calling
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful assistant that can perform math operations."),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        return create_openai_functions_agent(llm, tools, prompt)
    
    elif choice in ["groq", "anthropic", "google"]:
        # Non-OpenAI models - use structured chat
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful assistant that can perform math operations.\n\nYou have access to the following tools:\n{tools}\n\nUse the following format:\n\nQuestion: the input question you must answer\nThought: you should always think about what to do\nAction: the action to take, should be one of [{tool_names}]\nAction Input: the input to the action\nObservation: the result of the action\n... (this Thought/Action/Action Input/Observation can repeat N times)\nThought: I now know the final answer\nFinal Answer: the final answer to the original input question"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        return create_structured_chat_agent(llm, tools, prompt)
    
    else:
        raise ValueError(f"Unknown LLM choice: {choice}")

async def main():
    # Get the selected LLM
    llm = get_llm(PREFERRED_LLM)
    config = LLM_CONFIGS[PREFERRED_LLM]
    print(f"Using LLM: {config['name']} ({PREFERRED_LLM})")
    
    # Connect to the MCP SSE server
    async with sse_client(MCP_SSE_URL) as streams:
        async with ClientSession(streams[0], streams[1]) as session:
            await session.initialize()

            # Load MCP tools
            tools = await load_mcp_tools(session)
            print(f"Loaded {len(tools)} tools: {[tool.name for tool in tools]}")

            # Create the agent using the appropriate method for the LLM
            agent = create_agent_for_llm(llm, tools, PREFERRED_LLM)

            # Use AgentExecutor to get intermediate steps
            agent_executor = AgentExecutor(
                agent=agent, 
                tools=tools, 
                verbose=True,
                handle_parsing_errors=True,
                max_iterations=10,
                return_intermediate_steps=True
            )

            # Run the agent with a sample query
            response = await agent_executor.ainvoke({"input": "What's (3 + 5) x 12?"})
            print(f"Response keys: {response.keys()}")
            print(f"Response: {response}")

            # Extract final answer
            final_answer = response.get("output", "No output found")

            # Format the response with intermediate steps
            reasoning_steps = []
            thinking_process = ""

            # Process intermediate steps to get function calls and parameters
            if "intermediate_steps" in response:
                print(f"Found {len(response['intermediate_steps'])} intermediate steps")
                for i, (action, observation) in enumerate(response["intermediate_steps"]):
                    params = json.dumps(action.tool_input, indent=2)
                    step_info = (
                        f"**Step {i+1}:**\n"
                        f"**Tool Call:** `{action.tool}`\n"
                        f"**Parameters:**\n```json\n{params}\n```\n"
                        f"**Observation:** `{observation}`\n"
                    )
                    reasoning_steps.append(step_info)
                    thinking_process += f"\n{action.log}\n"
            else:
                print("No intermediate steps found")

            # Format the final response with better structure
            if reasoning_steps:
                formatted_response = f"<think>\n{thinking_process}\n</think>\n\n**Tool Calls and Results:**\n" + "\n".join(reasoning_steps) + f"\n\n**Final Answer:** {final_answer}"
            else:
                formatted_response = f"<think>\n{thinking_process}\n</think>\n\n{final_answer}"
            
            print("\n=== Formatted Response ===")
            print(formatted_response)

if __name__ == "__main__":
    asyncio.run(main())