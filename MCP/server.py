import sys


from mcp.server.mcpserver import MCPServer


mcp = MCPServer(name="calculator")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


if __name__ == "__main__":
    # Default to "sse" so client-sse.py can connect on port 8000.
    # To run in stdio mode: python server.py stdio
    transport = sys.argv[1] if len(sys.argv) > 1 else "sse"

    if transport == "sse":
        print("Starting MCP server with SSE transport on http://127.0.0.1:8000/sse ...", file=sys.stderr)
        mcp.run(transport="sse", host="127.0.0.1", port=8000)
    else:
        print("Starting MCP server with stdio transport...", file=sys.stderr)
        mcp.run(transport="stdio")
