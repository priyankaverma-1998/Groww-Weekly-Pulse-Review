import asyncio
import sys
from mcp.client.stdio import stdio_client
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters

async def main():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["dummy_mcp_server.py"],
    )

    print("Connecting to dummy MCP server...")
    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            # Initialize the session
            await session.initialize()
            print("Connected and initialized.")

            # List available tools
            tools = await session.list_tools()
            print("\nAvailable Tools:")
            for tool in tools.tools:
                print(f"- {tool.name}: {tool.description}")

            # Test Google Docs MCP Connection (Task 1.2)
            print("\n--- Testing Google Docs MCP Connection ---")
            doc_result = await session.call_tool(
                "create_document", 
                {"title": "Weekly Pulse - 2026-07-15", "content": "Dummy pulse content."}
            )
            print(f"Result: {doc_result.content[0].text}")

            # Test Gmail MCP Connection (Task 1.3)
            print("\n--- Testing Gmail MCP Connection ---")
            draft_result = await session.call_tool(
                "create_draft", 
                {"to": "team@example.com", "subject": "Mobile Feedback Pulse - Week 28", "body": "Link to doc"}
            )
            print(f"Result: {draft_result.content[0].text}")

            print("\nPhase 1 Milestone successfully tested.")

if __name__ == "__main__":
    asyncio.run(main())
