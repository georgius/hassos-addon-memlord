# Memlord

[Memlord](https://github.com/MyrikLD/memlord) is a memory server for AI agents.
Agents connect to it over MCP (Model Context Protocol) to save memories and to
search them later. Each person has their own account and memories, and can share
some of them in workspaces.

This app runs Memlord in Home Assistant and stores its data in an external
PostgreSQL database.

## Requirements

- **PostgreSQL 15 or newer with the `vector` extension (pgvector).** The database
  is not part of this app. The
  [TimescaleDB app](https://github.com/expaso/hassos-addon-timescaledb) contains
  pgvector and is used in the examples below. Any other PostgreSQL server that
  Home Assistant can reach works too.
- **Internet access on the first start**, to download the embedding model (about
  470 MB) from Hugging Face. It is kept afterwards.
- **A fixed address** for your Home Assistant device, set in your router. Clients
  sign in through this address.
- To use Memlord from Home Assistant: a conversation agent that supports AI
  tools, and the
  [Model Context Protocol Client](https://www.home-assistant.io/integrations/mcp/)
  integration.

## Setup

### 1. Prepare the database

Skip the first step if you already have a PostgreSQL server.

1. Install the TimescaleDB app from the repository
   `https://github.com/expaso/hassos-addons`, set its `postgres_password` option
   and start it.
2. Connect to the server as the `postgres` superuser, for example with pgAdmin,
   and create a user and a database:

   ```sql
   CREATE USER memory_user WITH PASSWORD 'PASSWORD';
   CREATE DATABASE memory OWNER memory_user;
   ```

3. Connect to the new `memory` database, still as the superuser, and enable
   pgvector:

   ```sql
   CREATE EXTENSION IF NOT EXISTS vector;
   ```

Memlord creates its tables itself, and updates them when it starts.

### 2. Configure and start the app

1. On the **Configuration** tab, set at least `database_url` and `base_url`:

   ```yaml
   database_url: postgresql+asyncpg://memory_user:PASSWORD@77b2833f-timescaledb:5432/memory
   base_url: http://192.168.1.50:8020
   allow_registration: true
   home_assistant_users:
     - Alice
     - Bob
   ```

2. Start the app and wait until the log shows `Ready`. The first start can take
   several minutes because of the model download.

### 3. Create accounts

1. Choose **Open web UI** and create an account for each person. The email
   address is only a login name; no mail server is needed.
2. Keep the passwords safe. The app has no mail server settings, so a forgotten
   password cannot be reset by email.
3. Turn off `allow_registration` and restart the app.

## Options

### `database_url` (required)

The database connection, in the form
`postgresql+asyncpg://USER:PASSWORD@HOST:PORT/DATABASE`.

- Keep the `postgresql+asyncpg://` prefix; plain `postgresql://` does not work.
- URL-encode special characters in the password, for example `@` as `%40`, `/`
  as `%2F` and `%` as `%25`.
- `77b2833f-timescaledb` is the internal host name of the TimescaleDB app when it
  is installed from the repository above. Its port does not have to be opened in
  its network settings. For another server, use its host name or IP address.

### `base_url` (required)

The address that browsers and clients use to reach Memlord, for example
`http://192.168.1.50:8020`.

- Do not add a slash or a path at the end.
- Use the same address in every client. Sign-in fails through a different one.
- The port must match the one on the **Network** card, `8020` by default.
- `http://` is accepted only for private IP addresses, names without a dot, and
  names ending in `.local`, `.lan`, `.home.arpa` or `.internal`. Anything else
  needs `https://`.

### `allow_registration` (default: `true`)

Lets anyone who can open Memlord create an account. Turn it off once everyone has
one.

### `home_assistant_users` (default: empty)

One name for each person who uses Memlord through Home Assistant. The names are
only labels and do not have to match Home Assistant or Memlord accounts.

The app log shows an OAuth Client ID and Secret for each name on every start.
Never share one between two people: signing in with it moves the existing
connection to the other person's memories. Removing a name only stops showing its
credentials; it does not revoke them.

Restart the app after changing any option.

## Connect Home Assistant

Repeat these steps for each person:

1. Add the person's name to `home_assistant_users` and restart the app.
2. Go to **Settings** > **Devices & services** > **Add integration** and select
   **Model Context Protocol Client**. This is not the integration called only
   Model Context Protocol, which works in the opposite direction.
3. Enter `<base_url>/mcp`, for example `http://192.168.1.50:8020/mcp`.
4. Enter that person's OAuth Client ID and Secret from the app log. If Home
   Assistant offers existing credentials, choose to set up new ones.
5. Sign in with that person's Memlord account and choose **Allow**. If the browser
   is signed in to another account, sign out first.
6. Rename the new entry, since every one is called Memlord.
7. In the settings of that person's conversation agent, select it under **AI
   tools**.

The sign-in returns through the My Home Assistant integration, which is on by
default.

## Connect other agents

Claude Code:

```shell
claude mcp add --transport http memlord <base_url>/mcp
```

Then run `/mcp` in Claude Code to sign in.

Agents that cannot open a browser can use an API key from the account page in the
web UI, sent as the header `Authorization: Bearer mk_...`.

## Backups

Memories and accounts are in the external database, so **back up that database
too**. If you use the TimescaleDB app, include it in the Home Assistant backup.

The backup of this app contains only its options, the sign-in key and the
Home Assistant credentials. The embedding model is left out and downloaded again
when it is missing.

## Security

- With an `http://` address, traffic is not encrypted. Keep it on your home
  network, or put an HTTPS proxy in front of it and set `base_url` to the HTTPS
  address.
- The app log contains OAuth client secrets when `home_assistant_users` is set.
  Remove them before you share the log.

## Troubleshooting

**`database_url is not set`**: fill in the option and start the app again.

**`Cannot reach the database at ...`**: the app waits 5 minutes for the database.
Check that it is running and that the host name and port are correct.

**Error about permission to create the extension `vector`**: enable the extension
as the superuser, in the database named in `database_url` (setup step 1).

**`base_url ... is not a home network address`**: use a local address, or
`https://`.

**Sign-in fails or redirects to a wrong address**: `base_url` differs from the
address the client uses. Correct it, restart the app and connect again.

**Home Assistant shows another person's memories**: two people used the same OAuth
credentials. Give each of them their own name in `home_assistant_users`, then
remove the integration entry and add it again with the new credentials.

For problems with Memlord itself, see the
[Memlord repository](https://github.com/MyrikLD/memlord). For problems with this
app, [open an issue](https://github.com/georgius/hassos-addon-memlord/issues).
