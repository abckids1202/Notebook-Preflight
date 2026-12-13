"""Print a short-lived review link. It never writes the token to disk."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.invites import create_invite


def main() -> int:
    key = os.getenv("NOTEBOOK_PREFLIGHT_INVITE_SIGNING_KEY", "").encode("utf-8")
    origin = os.getenv("NOTEBOOK_PREFLIGHT_PUBLIC_ORIGIN", "")
    try:
        token = create_invite(key, origin)
    except ValueError as exc:
        print(f"Cannot create invite: {exc}", file=sys.stderr)
        return 2
    print("This bearer link grants review access for up to 24 hours. Share it only with the intended reviewer.")
    print(f"{origin.rstrip('/')}/#invite={token}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
