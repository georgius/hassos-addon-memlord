# Memlord

Memlord as a Home Assistant app, storing its data in an external PostgreSQL
database, such as the TimescaleDB app.

## Options

- **database_url**: the database connection, for example
  `postgresql+asyncpg://memory_user:PASSWORD@77b2833f-timescaledb:5432/memory`.
  URL-encode special characters in the password. The database must exist and have
  the `vector` extension (pgvector) enabled.
- **base_url**: the address you use to reach Memlord, with no slash at the end,
  for example `http://192.168.1.50:8020`. Use your Raspberry Pi's IP address and
  give it a fixed address in your router. Sign-in fails if clients connect
  through a different address.
- **allow_registration**: lets people create accounts. Turn it off once
  everyone has one.
- **home_assistant_users**: one name per person who uses Memlord through Home
  Assistant. The app log then shows an OAuth Client ID and Secret for each name.
  Never share one between two people: signing in with it moves the existing
  connection to the other person's memories.

## First start

The first start downloads an embedding model from Hugging Face. Wait until the
log shows `Ready`, then choose **Open web UI** and create an account per person.
The email address is only a login name; no mail server is needed.

## Connect Home Assistant (repeat for each person)

1. Settings > Devices & services > Add integration > Model Context Protocol
   Client.
2. Enter `<base_url>/mcp`.
3. Enter that person's OAuth Client ID and Secret from the app log.
4. Sign in with that person's Memlord account and choose Allow. If the browser is
   signed in to another account, sign out first.
5. Rename the new entry, since every one is called Memlord.
6. In that person's conversation agent, select it under AI tools.

The credentials need the My Home Assistant integration, which is on by default.

## Connect other agents

Claude Code: `claude mcp add --transport http memlord <base_url>/mcp`

Agents that cannot open a browser can use an API key from the account page, sent
as `Authorization: Bearer mk_...`.

## Backups

Memories and accounts are in the external database, so back up that database too.
The backup of this app only contains its settings and sign-in keys, not the
embedding model, which is downloaded again when it is missing.

## Security

With an `http://` address, traffic is not encrypted, and only local addresses are
accepted. Keep it on your home network, or put an HTTPS proxy in
front of it and set `base_url` to the HTTPS address.
