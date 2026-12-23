"""Start Memlord, allowing a plain http:// base_url on the home network.

The MCP library only accepts http:// for localhost. That check is relaxed here
for private addresses and local host names. Public addresses still need https://.
"""

import ipaddress
import os
import sys
from urllib.parse import urlsplit

import mcp.server.auth.routes as auth_routes


def is_local(host: str) -> bool:
    try:
        return ipaddress.ip_address(host).is_private
    except ValueError:
        return "." not in host or host.endswith((".local", ".lan", ".home.arpa", ".internal"))


base_url = urlsplit(os.environ["MEMLORD_BASE_URL"])
if base_url.scheme != "https":
    if not is_local(base_url.hostname or ""):
        sys.exit(
            f"[memlord-app] base_url {base_url.geturl()} is not a home network address. "
            "Use the Raspberry Pi's local IP address, or an https:// address."
        )
    original = auth_routes.validate_issuer_url

    def validate_issuer_url(url) -> None:
        # Keep the library's other checks, but run them as if this were https.
        original(type(url)(str(url).replace("http://", "https://", 1)))

    auth_routes.validate_issuer_url = validate_issuer_url

from memlord.main import main  # noqa: E402

main()
