"""Create one Memlord OAuth client per name in the home_assistant_users option.

Memlord ties each OAuth client to the account that last signed in with it, so
every Home Assistant user needs a client of their own.
"""

import json
import os
import time
import urllib.request
from pathlib import Path

SERVER = "http://127.0.0.1:8000"
STORE = Path("/data/ha_clients.json")
REDIRECT = "https://my.home-assistant.io/redirect/oauth"


def wait_until_ready() -> None:
    while True:
        try:
            with urllib.request.urlopen(f"{SERVER}/health", timeout=5):
                return
        except OSError:
            time.sleep(2)


def register(name: str) -> dict[str, str]:
    body = {
        "client_name": f"Home Assistant ({name})",
        "redirect_uris": [REDIRECT],
        "token_endpoint_auth_method": "client_secret_post",
    }
    request = urllib.request.Request(
        f"{SERVER}/register",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        client = json.load(response)
    return {"client_id": client["client_id"], "client_secret": client["client_secret"]}


def main() -> None:
    options = json.loads(Path("/data/options.json").read_text())
    names = [n.strip() for n in options.get("home_assistant_users") or [] if n.strip()]
    clients = json.loads(STORE.read_text()) if STORE.exists() else {}
    wait_until_ready()
    for name in dict.fromkeys(names):
        if name not in clients:
            clients[name] = register(name)
            temporary = STORE.with_suffix(".tmp")
            temporary.touch(mode=0o600)
            temporary.write_text(json.dumps(clients, indent=2))
            os.replace(temporary, STORE)
        print(
            f"[memlord-app] Home Assistant credentials for {name}:\n"
            f"    OAuth Client ID:     {clients[name]['client_id']}\n"
            f"    OAuth Client Secret: {clients[name]['client_secret']}",
            flush=True,
        )
    print(f"[memlord-app] Ready. MCP URL: {options['base_url']}/mcp", flush=True)


if __name__ == "__main__":
    main()
