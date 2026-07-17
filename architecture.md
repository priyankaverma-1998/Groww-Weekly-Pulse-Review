# System Architecture: Mobile Store Feedback Pulse

## 1. System Overview
The Mobile Store Feedback Pulse system is an automated agentic workflow designed to ingest raw mobile store reviews, extract meaningful insights using Large Language Models (LLMs), and distribute a concise weekly summary via Google Workspace. The core architectural principle is the use of the **Model Context Protocol (MCP)** for all external system interactions (Google Docs and Gmail), avoiding bespoke API integration and manual OAuth management.

### High-Level Architecture Diagram

```mermaid
graph TD
    A[App/Play Store Reviews Export] -->|Raw Data| B(Data Ingestion & Sanitization)
    B -->|Sanitized Reviews| C{LLM Orchestrator Agent}
    
    subgraph External Tools via MCP
        D[Google Docs MCP Server]
        E[Gmail MCP Server]
    end
    
    C -->|Drafting Request| I[Groq LLM: Fast Report & Email Generation]
    I -->|Final Content| C
    
    C -->|Tool Call: Create/Update Doc| D
    C -->|Tool Call: Create Draft Email| E
    
    D -.->|Syncs to| F[Google Docs Document]
    E -.->|Syncs to| G[Gmail Drafts]
    
    C -.->|Outputs| H[Weekly Pulse: Themes, Quotes, Actions]
```

## 2. Core Components

### A. Data Ingestion & Sanitization Layer
- **Input**: Exported CSV or JSON files from the Apple App Store and Google Play Store containing reviews from the last 8–12 weeks.
- **Responsibilities**:
  - Parse the raw data (rating, title, text, date).
  - **PII Stripping (Crucial)**: Ensure no personally identifiable information (usernames, emails, device IDs) passes into the processing engine. 

### B. LLM Orchestrator Agent
The "brain" of the system. It processes the sanitized data and orchestrates the creation of the deliverables. It delegates the final writing tasks to **Groq LLM** to ensure rapid and high-quality generation of the final report and email draft.
- **Responsibilities**:
  - **Thematic Clustering**: Group the reviews into a maximum of 5 distinct themes (e.g., onboarding, payments, KYC).
  - **Summarization**: Distill the data into the top 3 themes.
  - **Extraction**: Select 3 authentic, unedited (but anonymized) user quotes representing the top themes.
  - **Action Generation**: Formulate 3 concrete action ideas based on the feedback.
  - **Formatting**: Ensure the final output is ≤ 250 words and highly scannable.

### C. MCP Integration Layer
This layer handles all communication with Google services, strictly adhering to the MCP pattern rather than direct REST API calls.
- **Google Docs MCP Server**: Exposes tools for the Agent to create a new document or append to an existing one. The Agent uses this to publish the weekly one-pager.
- **Gmail MCP Server**: Exposes tools for the Agent to create email drafts. The Agent uses this to draft a notification email containing the weekly pulse (or a link to it) for the target stakeholders.

## 3. Data Flow

1. **Trigger**: A scheduled job or manual trigger initiates the weekly run, pointing to the latest review exports.
2. **Ingest**: The system loads the reviews, strips PII, and formats them into a context prompt for the LLM.
3. **Analyze & Generate**: The LLM Orchestrator groups the reviews into themes. It then leverages **Groq LLM** to rapidly draft the final weekly pulse report (Top 3 themes, 3 quotes, 3 actions) and the final email template before proceeding.
4. **Publish**: The LLM Orchestrator invokes the `create_document` or `update_document` tool exposed by the **Google Docs MCP Server**, passing the drafted pulse.
5. **Notify**: The LLM Orchestrator invokes the `create_draft` tool exposed by the **Gmail MCP Server**, inserting the link to the generated Google Doc and setting the recipient to the user's alias.
6. **Completion**: The stakeholders (Product, Support, Leadership) can seamlessly review the Doc and take action.

## 4. Security & Compliance
- **Authentication**: Offloaded to the respective MCP servers. The core application does not directly handle Google OAuth tokens or client secrets.
- **Data Privacy**: Strictly adheres to processing public data only. No scraping behind store logins. PII is scrubbed before analysis.
- **Stateless Operation**: The orchestrator does not need to store reviews in a database; it operates on the provided exports in memory, minimizing data footprint.
