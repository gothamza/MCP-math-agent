from models.models import *
from langgraph.graph import StateGraph, START, END
from typing import TypedDict, List, Union
import json

# CORRECT IMPORTS: Use the standard agent creation tools from langchain
from langchain.agents import create_react_agent, AgentExecutor, create_openai_functions_agent, create_structured_chat_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# Imports for MCP connection
from mcp import ClientSession
from mcp.client.sse import sse_client
from langchain_mcp_adapters.tools import load_mcp_tools


# ----------------------------------------------------
# Configuration
# ----------------------------------------------------
mcp_url = "http://math:8002/sse"
MODEL_KEY = "GitHub/gpt-4o"  # A powerful model is best for ReAct agents

# ----------------------------------------------------
# Graph State Definition
# ----------------------------------------------------
class MCPState(TypedDict):
    messages: List[Union[HumanMessage, AIMessage]]

# ----------------------------------------------------
# System Prompt for the Agent
# ----------------------------------------------------
SYSTEM_PROMPT = """You are a powerful reasoning agent. Your goal is to answer the user's latest question.
Use the provided chat history for context ONLY IF it is relevant to the current question.

You have access to the following tools:
{tools}

To use a tool, you MUST use the following format:

Thought: Do I need to use a tool? Yes. I need to figure out [what to do]. I should use the [tool name] tool.
Action: The name of the tool to use, which must be one of [{tool_names}].
Action Input: The input to the tool, formatted as a JSON object.
Observation: [The result from the tool will be inserted here]

When you have the final answer, you MUST use this format:

Thought: Do I need to use a tool? No. I have the final answer.
Final Answer: [Your final answer to the user's original question]
---
**IMPORTANT RULES FOR COMPLEX PROBLEMS (like math):**
1.  **Break It Down:** For multi-step problems like "(3 + 5) * 12", you MUST break it down into smaller parts.
2.  **One Tool at a Time:** Use only ONE tool per Thought/Action/Action Input block.
3.  **Use Observations:** Use the result (Observation) from the previous step as input for the next step.
---
Now, begin!
"""

# Simple prompt for OpenAI function calling
SIMPLE_SYSTEM_PROMPT = """You are a helpful assistant that can perform math operations. 
You have access to math tools. When given a math problem, you MUST use the available tools to solve it step by step. 
Do not try to solve it in your head - use the tools provided."""

# ----------------------------------------------------
# LangGraph Node Function
# ----------------------------------------------------
async def mcp_tool_node(state: MCPState):
    """
    This node connects to an MCP service and runs a ReAct agent to answer a question.
    It captures the agent's reasoning for display in the frontend.
    """
    print("--- MCP Tool Node Executing ---")
    
    messages = state["messages"]

    async with sse_client(mcp_url) as streams:
        async with ClientSession(streams[0], streams[1]) as session:
            await session.initialize()

            tools = await load_mcp_tools(session)
            
            model = AVAILABLE_MODELS.get(MODEL_KEY)
            if not model:
                raise RuntimeError(f"Model '{MODEL_KEY}' not configured in models.py")
            
            # Create the appropriate agent based on the model type
            if "GitHub" in MODEL_KEY or "openai" in MODEL_KEY.lower():
                # Use OpenAI function calling for GitHub/OpenAI models
                prompt = ChatPromptTemplate.from_messages([
                    ("system", SIMPLE_SYSTEM_PROMPT),
                    ("human", "{input}"),
                    MessagesPlaceholder(variable_name="agent_scratchpad"),
                ])
                agent = create_openai_functions_agent(model, tools, prompt)
            else:
                # Use structured chat for other models
                prompt = ChatPromptTemplate.from_messages([
                    ("system", SYSTEM_PROMPT),
                    MessagesPlaceholder(variable_name="chat_history"),
                    ("human", "{input}"),
                    MessagesPlaceholder(variable_name="agent_scratchpad"),
                ])
                agent = create_structured_chat_agent(model, tools, prompt)
            
            # Use AgentExecutor to get intermediate steps
            agent_executor = AgentExecutor(
                agent=agent, 
                tools=tools, 
                verbose=True,
                handle_parsing_errors=True,
                max_iterations=10,
                return_intermediate_steps=True
            )

            # Prepare the input dictionary based on the agent type
            if "GitHub" in MODEL_KEY or "openai" in MODEL_KEY.lower():
                # For OpenAI function calling, only provide input
                input_data = {"input": messages[-1].content}
            else:
                # For structured chat, provide chat history
                input_data = {
                    "input": messages[-1].content,
                    "chat_history": messages[:-1]
                }

            try:
                response = await agent_executor.ainvoke(input_data)
                
                final_answer = response.get("output", "I could not process that request.")
                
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
                ai_response_content = formatted_response

            except Exception as e:
                print(f"Agent execution error: {str(e)}")
                ai_response_content = f"I encountered an error while processing your request: {str(e)}"
            
            return {"messages": [AIMessage(content=ai_response_content)]}

# ----------------------------------------------------
# Graph Compilation
# ----------------------------------------------------
mcp_graph_openai = StateGraph(MCPState)
mcp_graph_openai.add_node("mcp_tools", mcp_tool_node)
mcp_graph_openai.add_edge(START, "mcp_tools")
mcp_graph_openai.add_edge("mcp_tools", END)

mcp_agent_openai_compiled = mcp_graph_openai.compile() 