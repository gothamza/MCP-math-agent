# math_server.py
from fastmcp import FastMCP
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp = FastMCP("MathServer")

@mcp.tool()
def add(a: int, b: int) -> int:
    """
    Adds two integer numbers. The input must be a JSON object 
    with two keys: 'a' and 'b'. For example: {"a": 5, "b": 10}
    """
    logger.info(f"🔢 add() called with a={a}, b={b}")
    result = a + b
    logger.info(f"✅ add() result: {result}")
    return result

@mcp.tool()
def multiply(a: int, b: int) -> int:
    """
    Multiplies two integer numbers. The input must be a JSON object 
    with two keys: 'a' and 'b'. For example: {"a": 5, "b": 10}
    """
    logger.info(f"✖ multiply() called with a={a}, b={b}")
    result = a * b
    logger.info(f"✅ multiply() result: {result}")
    return result

if __name__ == "__main__":
    # S t a t e l e s s HTTP, SSE transport
    mcp.run(transport="sse", host="0.0.0.0", port=8000)