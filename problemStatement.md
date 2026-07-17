# Problem Statement: Mobile Store Feedback Pulse

## Goal
The goal is to turn raw mobile-store feedback into a weekly pulse that the team can scan in minutes to understand what users care about, what they actually said, and what to do next. Reviews are public; the task is to aggregate, theme, summarize, and deliver insights through familiar surfaces—Google Docs for the written pulse and Gmail for a draft email—using MCP (Model Context Protocol) without manually handling credentials or REST wiring.

## End-to-End Flow
What "done" looks like:
1. **Pull** recent App Store and Play Store reviews for your product (within constraints).
2. **Cluster** them into a small set of themes and distill a one-page weekly note.
3. **Publish** the note to Google Docs where stakeholders can read it.
4. **Draft** an email to yourself (or an alias) via Gmail that contains or links to the weekly pulse.

## Deliverables
The weekly one-page pulse must include:
- **Top Themes**: What people are talking about most.
- **Real User Quotes**: Verbatim snippets from reviews (no invented wording).
- **Three Action Ideas**: Concrete next steps grounded in the themes.
- **Email Draft**: Send yourself a draft email containing this weekly note (or a clear pointer to it).

## Target Audience & Value Proposition
| Audience | Why |
| :--- | :--- |
| **Product / Growth** | Prioritize fixes and improvements from real signals |
| **Support** | Align messaging with what users are actually saying |
| **Leadership** | One-page health check without drowning in raw reviews |

## Key Requirements (What You Must Build)
- **Import**: Fetch reviews from roughly the last 8–12 weeks (fields like rating, title, text, date).
- **Group**: Cluster reviews into at most **5 themes** (e.g., onboarding, KYC, payments, statements, withdrawals).
- **Generate**: Create a weekly one-page note featuring:
  - Top 3 themes (subset of the 5 themes)
  - 3 real user quotes
  - 3 action ideas
- **Notify**: Draft an email with the note.

## Technical Architecture: Integrations via MCP
- Use **MCP (Model Context Protocol)** servers for Google Docs and Gmail.
- Create/update the pulse document and create the draft message using MCP tools.
- **Do not** integrate Google APIs directly (no bespoke OAuth client + REST client code). Lean on the MCP pattern so Docs and Gmail stay consistent with the tooling and avoid duplicating auth/HTTP plumbing.
- The requirement is MCP-first, not "call Google APIs manually."

## Key Constraints
- **Reviews**: Use public review exports only. No scraping behind store logins or violating Terms of Service.
- **Themes**: Maximum 5 themes for clustering; the written pulse highlights the top 3.
- **Length**: Keep the note scannable and ≤250 words where applicable.
- **Privacy**: Do not include PII (Personally Identifiable Information). No usernames, emails, device IDs, or other identifiable reviewer data in any artifact. Quotes must be anonymous / stripped as needed.
