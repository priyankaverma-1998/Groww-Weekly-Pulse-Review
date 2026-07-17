import asyncio
from mcp.server import Server, NotificationOptions
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
import mcp.types as types

app = Server("dummy-google-workspace-mcp")

@app.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="create_document",
            description="Create a dummy Google Doc.",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["title", "content"]
            }
        ),
        types.Tool(
            name="update_document",
            description="Update a dummy Google Doc.",
            inputSchema={
                "type": "object",
                "properties": {
                    "doc_id": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["doc_id", "content"]
            }
        ),
        types.Tool(
            name="create_draft",
            description="Create a dummy Gmail draft.",
            inputSchema={
                "type": "object",
                "properties": {
                    "to": {"type": "string"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"}
                },
                "required": ["to", "subject", "body"]
            }
        )
    ]

@app.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    if not arguments:
        arguments = {}

    if name == "create_document":
        title = arguments.get("title", "Untitled")
        return [
            types.TextContent(
                type="text",
                text=f"Successfully created Google Doc '{title}' with dummy ID: dummy-doc-id-123"
            )
        ]
    
    elif name == "update_document":
        doc_id = arguments.get("doc_id")
        return [
            types.TextContent(
                type="text",
                text=f"Successfully updated Google Doc {doc_id}."
            )
        ]
        
    elif name == "create_draft":
        to_email = arguments.get("to")
        subject = arguments.get("subject", "No Subject")
        return [
            types.TextContent(
                type="text",
                text=f"Successfully created draft email to '{to_email}' with subject '{subject}'. Dummy Draft ID: dummy-draft-id-456"
            )
        ]

    else:
        raise ValueError(f"Unknown tool: {name}")

async def main():
    options = InitializationOptions(
        server_name="dummy-google-workspace",
        server_version="0.1.0",
        capabilities=app.get_capabilities(
            notification_options=NotificationOptions(),
            experimental_capabilities={},
        )
    )
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            options
        )

if __name__ == "__main__":
    asyncio.run(main())
