"""Run an invite-protected hosted-mode API on loopback for browser E2E only."""

from __future__ import annotations

import sys
from pathlib import Path

import uvicorn

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app import create_app
from backend.runtime import RuntimeSettings


# Deliberately public test-only credential. Never reuse it outside this loopback test.
TEST_SIGNING_KEY = b"local-e2e-only-signing-key-not-a-secret-2026"


def main() -> None:
    settings = RuntimeSettings(
        mode="hosted",
        allowed_hosts=("127.0.0.1",),
        public_origin="https://127.0.0.1:5174",
        invite_signing_key=TEST_SIGNING_KEY,
    )
    uvicorn.run(
        create_app(settings=settings),
        host="127.0.0.1",
        port=8001,
        log_level="warning",
        access_log=False,
    )


if __name__ == "__main__":
    main()
