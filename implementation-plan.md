# Phase-Wise Implementation Plan: Mobile Store Feedback Pulse

Based on the architecture and problem statement, the development of the Mobile Store Feedback Pulse system will be broken down into five distinct phases.

## Phase 1: Environment Setup & MCP Integration
**Goal**: Establish the foundation and ensure reliable connectivity with the Model Context Protocol (MCP) servers for Google Workspace.
* **Task 1.1 - Project Initialization**: Set up the project repository, define dependencies (e.g., Python/Node.js environment, LLM SDKs).
* **Task 1.2 - Google Docs MCP Connection**: Configure and test the connection to the Google Docs MCP server. Verify the agent can successfully invoke the `create_document` and `update_document` tools.
* **Task 1.3 - Gmail MCP Connection**: Configure and test the connection to the Gmail MCP server. Verify the agent can successfully invoke the `create_draft` tool with a specific alias/recipient.
* **Milestone**: The agent can programmatically create a dummy document in Google Docs and a dummy draft in Gmail using MCP tools.

## Phase 2: Data Ingestion & Sanitization Layer
**Goal**: Build a robust pipeline to ingest raw review exports and prepare them securely for the LLM.
* **Task 2.1 - File Parsers**: Develop parsers to read the exported CSV/JSON files from both the Apple App Store and Google Play Store. Extract necessary fields: `rating`, `title`, `text`, and `date`.
* **Task 2.2 - Data Cleaning & PII Stripping Module**: 
  * Implement logic (regex-based and/or lightweight NLP) to scrub personally identifiable information (PII) such as emails, usernames, and device IDs from the review text.
  * Implement filtering to discard invalid reviews: remove reviews with fewer than 8 words, remove reviews containing emojis, and filter out reviews written in Hindi.
* **Task 2.3 - Data Structuring**: Format the sanitized data into a structured context window suitable for the LLM Orchestrator.
* **Milestone**: A clean, anonymized dataset of the last 8-12 weeks of reviews is ready for LLM consumption.

## Phase 3: LLM Orchestrator & Analysis Engine
**Goal**: Develop the "brain" of the system that performs thematic clustering and delegates final content generation to Groq LLM.
* **Task 3.1 - Batch Processing Strategy (Map-Reduce)**: Since the 600+ cleaned reviews may exceed the standard 8k token context limits of fast Groq models (like Llama-3-70b), implement a map-reduce batching mechanism. The reviews will be processed in chunks of 50-100 to extract initial themes, followed by a final reduction pass to consolidate them into the top 5 themes.
* **Task 3.2 - Prompt Engineering for Clustering**: Design LLM prompts to analyze the sanitized reviews and extract exactly 5 distinct themes based on current real-world data patterns (e.g., *Feature Requests [Option Trading, Charts]*, *Bugs & Glitches*, *Brokerage/Fees*, *Withdrawal Issues*, *UI/UX Feedback*).
* **Task 3.3 - Insight & Quote Extraction**: Ensure the LLM extracts at least one direct user quote (anonymized) and one actionable recommendation for the product team for each of the top 3 themes.
* **Task 3.4 - Structured JSON Output**: Force the Groq LLM to output its final analysis in a strict JSON schema so it can be programmatically parsed by Phase 4.
* **Milestone**: The script successfully takes the `clean_reviews.csv`, passes it through Groq via the orchestrator, and returns a structured JSON payload containing the top themes and quotes.

## Phase 4: Output Generation & Notification
**Goal**: Connect the Groq LLM-generated output to the live Remote MCP Server (hosted on Railway) to publish the results.
* **Task 4.1 - Payload Parsing & Formatting**: Write `publish_pulse.py` to parse the strict `phase3_output.json`. Filter down to only the top 3 themes and format them into a concise Markdown string.
* **Task 4.2 - Remote MCP Connection (SSE)**: Establish a Server-Sent Events (SSE) connection to the live Railway-hosted MCP Server (`https://web-production-7fe5.up.railway.app/sse`).
* **Task 4.3 - Document Appending**: Invoke the `google_docs_append` tool provided by the MCP server to append the formatted Markdown string directly to the target live Google Doc. Ensure the appended text remains strictly under the 250-word limit.
* **Task 4.4 - Draft Email Creation**: Generate a short summary email containing a pointer/URL to the updated Google Doc. Invoke the `gmail_send_email` tool (with `is_draft=True`) to save it as a draft addressed to the stakeholder aliases.
* **Milestone**: The end-to-end flow successfully connects to the remote Railway MCP server, appends the pulse to a real Google Doc, and creates a real draft in Gmail.

## Phase 5: Testing, Refinement, & Deployment
**Goal**: Ensure end-to-end reliability, validate against constraints, and operationalize the workflow.
* **Task 5.1 - Map-Reduce & Schema Validation**: Validate the LLM orchestration across edge cases (e.g. extremely large review batches or rate limits) to ensure Groq always outputs valid JSON.
* **Task 5.2 - Live Integration Testing**: Verify the stability of the SSE connection to the Railway MCP server. Confirm that `google_docs_append` correctly parses and renders the Markdown in Google Docs.
* **Task 5.3 - Constraint Enforcement Testing**: Run tests to verify that the final Google Doc strictly highlights exactly 3 themes, contains exactly 1 quote and 1 action idea per theme, and physically does not exceed 250 words.
* **Task 5.4 - Security Review**: Conduct a final audit to ensure absolutely no PII or non-English/garbage text is leaking through the pipeline into the final live Google Docs or Gmail drafts.
* **Task 5.5 - Trigger Automation**: (Optional depending on environment) Set up a cron job, CI/CD pipeline schedule, or manual webhook to trigger this agentic workflow on a weekly cadence.
* **Milestone**: The system is fully tested against the live remote MCP server, constraints are verified, and it is ready for production use by the Product, Support, and Leadership teams.
