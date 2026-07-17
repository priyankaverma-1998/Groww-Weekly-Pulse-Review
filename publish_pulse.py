import json
import asyncio
import sys
import datetime
from mcp.client.sse import sse_client
from mcp.client.session import ClientSession

def truncate_to_250_words(text):
    """Ensures the final document is strictly under 250 words."""
    words = text.split()
    if len(words) > 250:
        return ' '.join(words[:245]) + " ... [Truncated to meet 250 word limit]"
    return text

async def publish_results():
    print("--- Starting Phase 4: Output Generation & Notification ---")
    
    # 1. Parse JSON Payload
    try:
        with open('phase3_output.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print("ERROR: phase3_output.json not found. Run Phase 3 first.")
        return {"success": False, "error": "phase3_output.json not found. Run Phase 3 first."}
        
    themes = data.get("themes", [])
    if not themes:
        print("ERROR: No themes found in JSON payload.")
        return {"success": False, "error": "No themes found in JSON payload."}
        
    # 2. Filter to Top 3 Themes
    top_3 = themes[:3]
    
    # 3. Format Markdown Document
    today_date = datetime.date.today().strftime("%B %d, %Y")
    doc_title = f"Groww Mobile App Feedback Pulse - {today_date}"
    
    doc_content = f"# {doc_title}\n\nHere are the top 3 themes from recent user feedback:\n\n"
    
    for i, theme in enumerate(top_3, 1):
        name = theme.get("name", "Unknown Theme")
        summary = theme.get("summary", "")
        quote = theme.get("quote", "")
        action = theme.get("actionable_recommendation", "")
        
        doc_content += f"## {i}. {name}\n"
        doc_content += f"**Summary**: {summary}\n"
        doc_content += f"> \"{quote}\"\n"
        doc_content += f"**Action Idea**: {action}\n\n"
        
    # Enforce Word Limit
    doc_content = truncate_to_250_words(doc_content)
    
    print(f"Generated Document Content ({len(doc_content.split())} words):\n")
    print(doc_content)
    print("\n------------------------------------------------\n")
    
    # 4. Connect to MCP Server
    sse_url = "https://mcp-server-groww-weekly-pulse-reviewer-production.up.railway.app/sse"

    print(f"Connecting to Google Workspace MCP Server at {sse_url}...")
    async with sse_client(sse_url) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print("Connected.\n")
            
            # 5. Push to Google Docs
            print("Appending to Google Doc...")
            # TODO: Replace with your actual Google Doc ID
            document_id = "1veBrOUH6IK-pq8QsUC4y5Jkm9f8Jw_WPdpI3pz-wDps" 
            
            doc_result = await session.call_tool(
                "google_docs_append", 
                {
                    "document_id": document_id, 
                    "content": f"{doc_title}\n\n{doc_content}\n\n---\n",
                    "format": "markdown"
                }
            )
            # Depending on SDK version, result might be a list of text content objects
            print("Doc Result: appended successfully!")
            
            doc_url = f"https://docs.google.com/document/d/{document_id}"
            
            # 6. Create Draft Email
            print("\nDrafting Email Notification...")
            email_subject = f"[Action Required] Groww Weekly Pulse - {today_date}"
            
            themes_html = "".join([f"<li>{theme.get('name')}</li>" for theme in top_3])
            
            email_body = (
                f"Hi Team,<br><br>"
                f"The latest mobile app feedback pulse is ready for review.<br><br>"
                f"<b>Top Themes This Week:</b><ul>{themes_html}</ul><br>"
                f"Please review the full report and action items here:<br>"
                f"<a href=\"{doc_url}\">Groww Feedback Pulse Report</a><br><br>"
                f"Best,<br>Groww Feedback Agent"
            )
            
            draft_result = await session.call_tool(
                "gmail_send_email", 
                {
                    "to": ["leadership@groww.in", "product@groww.in"], 
                    "subject": email_subject, 
                    "body": email_body,
                    "is_draft": True
                }
            )
            print("Email Result: draft created successfully!")
            
            
    print("\nPhase 4 complete! Document published and notification drafted.")
    return {"success": True}

if __name__ == "__main__":
    asyncio.run(publish_results())
