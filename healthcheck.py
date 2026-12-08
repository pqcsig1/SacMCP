"""Container healthcheck: exit 0 as soon as the MCP endpoint answers."""

import sys
import urllib.request

try:
    urllib.request.urlopen("http://127.0.0.1:8000/mcp", timeout=3)
except urllib.request.HTTPError:
    # Any HTTP status means the server is up; unauthenticated GETs are rejected with 4xx.
    sys.exit(0)
except Exception:
    sys.exit(1)
sys.exit(0)
