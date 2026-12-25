# Memlord

Long-term memory for your AI agents. Home Assistant conversation agents, Claude
Code and other MCP clients can save facts, preferences and decisions, and find
them again in later conversations.

- Search by meaning and by words, computed locally without a cloud service
- A separate account and separate memories for each person, plus shared
  workspaces
- Web UI to browse, edit, export and import memories

**Needs an external PostgreSQL database with the pgvector extension**, such as
the TimescaleDB app. Prepare it before the first start, as described in the
documentation.
