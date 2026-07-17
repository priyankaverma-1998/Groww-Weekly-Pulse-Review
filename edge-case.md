# Edge Cases & Corner Scenarios: Mobile Store Feedback Pulse

To ensure the system remains robust and reliable, the following edge cases and failure scenarios must be accounted for during implementation.

## 1. Data Ingestion & Formatting Exceptions
* **Empty or Missing Exports**: The raw CSV/JSON export might be empty or missing for a given week.
  * **Mitigation**: The orchestrator should detect empty datasets early and gracefully exit the pipeline, sending a "No new reviews this week" email rather than failing or hallucinating data.
* **Malformatted Data**: Schema changes in App Store or Play Store exports (e.g., a column name changes from `Review Text` to `User_Comment`).
  * **Mitigation**: Implement schema validation before processing. If validation fails, alert the admin immediately.
* **Context Window Overflow**: A massive influx of reviews (e.g., due to a viral bug) exceeding the LLM's context window.
  * **Mitigation**: Implement a truncation strategy (e.g., randomly sampling the most recent/helpful reviews) or a map-reduce chunking approach before thematic clustering.
* **Multi-Language Reviews**: Reviews in languages other than the primary business language.
  * **Mitigation**: Either pre-filter non-primary languages using basic heuristics or instruct the LLM to translate/ignore them during the clustering phase.

## 2. Privacy & PII Handling
* **Disguised PII**: Users attempting to bypass standard filters (e.g., "email me at john dot doe at gmail dot com" or dropping phone numbers).
  * **Mitigation**: Use aggressive regex patterns and potentially a lightweight dedicated NER (Named Entity Recognition) model before passing data to the main LLM. Instruct the main LLM to heavily penalize and scrub any residual PII.
* **False Positives**: The PII scrubber mistakenly redacts legitimate feedback (e.g., stripping the word "Apple" thinking it's a person's name).
  * **Mitigation**: Maintain an allowlist of common product terms and brand names to bypass PII stripping.

## 3. LLM Processing (Orchestrator & Groq LLM)
* **API Rate Limits / Downtime**: The primary LLM or Groq LLM API becomes unresponsive.
  * **Mitigation**: Implement exponential backoff retries. If the Groq LLM fails entirely, fallback to the primary orchestrator LLM for final generation, or alert the user of the outage.
* **Quote Hallucination**: The LLM invents user quotes instead of extracting verbatim snippets, violating a core requirement.
  * **Mitigation**: Implement a strict post-generation verification step (e.g., a simple string-matching script) to ensure the 3 selected quotes exist exactly as written in the sanitized input data.
* **Constraint Violations (Word Count)**: Groq LLM generates a summary exceeding the 250-word limit.
  * **Mitigation**: Programmatic word-count check. If exceeded, automatically trigger a re-prompt asking Groq to condense the output strictly below the limit.
* **Homogeneous Feedback**: All reviews for the week are generic (e.g., "good app", "nice", "bad").
  * **Mitigation**: Instruct the LLM to handle lack of distinct themes gracefully, outputting a generic health score rather than forcing 3 artificial themes.

## 4. MCP Integration (Google Docs & Gmail)
* **MCP Server Unreachable**: The connection to the local or remote MCP servers for Google services fails.
  * **Mitigation**: Implement health checks before the LLM processing begins to save API costs. Retry mechanisms should be in place.
* **Authentication/Permission Drops**: The MCP server's underlying OAuth token expires or the target Google folder restricts write access.
  * **Mitigation**: The MCP client should capture specific error codes (e.g., `401 Unauthorized` or `403 Forbidden`) and notify the system administrator immediately without failing silently.
* **Concurrent Executions**: Multiple triggers cause the workflow to run twice simultaneously, duplicating documents or sending multiple emails.
  * **Mitigation**: Introduce a locking mechanism (e.g., a simple lock file or status flag) at the start of the script to ensure only one instance runs at a time.
