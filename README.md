# Memlord for Home Assistant

A Home Assistant app (formerly add-on) repository with
[Memlord](https://github.com/MyrikLD/memlord), a self-hosted memory server for
AI agents. Home Assistant conversation agents, Claude Code and other clients
connect to it over MCP (Model Context Protocol) and can save things and find
them again in later conversations.

## What it depends on

| Dependency                                                    | Required | Notes                                                                                    |
| ------------------------------------------------------------- | -------- | ---------------------------------------------------------------------------------------- |
| Home Assistant with apps (Supervisor)                         | Yes      | On `amd64` or `aarch64`                                                                  |
| PostgreSQL 15 or newer with the `vector` extension (pgvector) | Yes      | **Not included.** For example the [TimescaleDB app][timescaledb], which contains pgvector |
| Internet access on the first start                            | Yes      | Downloads the embedding model, about 470 MB, from Hugging Face                           |
| Model Context Protocol Client integration                     | No       | Only to use Memlord from Home Assistant conversation agents                              |

The app is built on the official Memlord image, `ghcr.io/myrikld/memlord`.
Embeddings are computed locally, so no AI service or API key is needed for them.

## Installation

[![Add this repository to your Home Assistant.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fgeorgius%2Fhassos-addon-memlord)

1. Use the button above, or add
   `https://github.com/georgius/hassos-addon-memlord` as a repository in the
   app store.
2. Install **Memlord**, but do not start it yet.
3. Prepare the database and fill in the options as described in the
   [documentation](memlord/DOCS.md).
4. Start the app.

## Documentation

[memlord/DOCS.md](memlord/DOCS.md) covers the database setup, all options,
connecting Home Assistant and other agents, backups and troubleshooting. Home
Assistant shows the same text on the app's **Documentation** tab.

## License

Memlord itself is licensed by its authors under AGPL-3.0 or a commercial
license, see the [Memlord repository](https://github.com/MyrikLD/memlord#-license).

[timescaledb]: https://github.com/expaso/hassos-addon-timescaledb
