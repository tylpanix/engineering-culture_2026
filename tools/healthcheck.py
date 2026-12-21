"""Check the service health endpoint and return a shell-friendly exit code."""

import sys
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python tools/healthcheck.py <service-url>", file=sys.stderr)
        return 2

    url = f"{sys.argv[1].rstrip('/')}/health"
    try:
        with urlopen(url, timeout=3) as response:
            if response.status == 200:
                print("Healthcheck OK")
                return 0
            print(f"Healthcheck failed: HTTP {response.status}", file=sys.stderr)
            return 1
    except (HTTPError, URLError, TimeoutError, OSError) as exc:
        print(f"Healthcheck failed: {type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
