"""Opt-in provider smoke check using only the bundled SYN-019 fixture."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient

from backend.ai_provider import AIConfig
from backend.app import create_app


CASE_ID = "SYN-019"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--send-synthetic-fixture",
        action="store_true",
        help="explicitly allow sending redacted heuristic excerpts from synthetic case SYN-019 to the configured provider",
    )
    args = parser.parse_args(argv)
    if not args.send_synthetic_fixture:
        print("No provider request sent. Re-run with --send-synthetic-fixture to send only synthetic case SYN-019.")
        return 2
    if AIConfig.from_environment() is None:
        print("SKIP: no complete HTTPS (or loopback HTTP) AI provider configuration is available in the API environment.")
        return 2

    with TestClient(create_app(), base_url="http://127.0.0.1") as client:
        fixture_response = client.get(f"/api/fixtures/{CASE_ID}")
        if fixture_response.status_code != 200:
            print("FAIL: bundled synthetic fixture could not be loaded.")
            return 1
        fixture = fixture_response.json()
        review = client.post("/api/review", json={
            "profile_id": fixture["profile_id"],
            "fixture_case_id": CASE_ID,
            "notebook_name": fixture["notebook_name"],
            "notebook_text": fixture["notebook_text"],
            "submission_name": fixture["submission_name"],
            "submission_text": fixture["submission_text"],
            "available_files": fixture["available_files"],
            "ai_opt_in": True,
        })
        if review.status_code != 200:
            print("FAIL: local API rejected the synthetic provider check.")
            return 1
        result = review.json()
        explanations = [item for item in result.get("findings", []) if item.get("ai_explanation")]
        if result.get("ai_status") != "added" or not explanations:
            print("FAIL: the configured provider did not return a usable, cited explanation for SYN-019.")
            return 1

    print(f"PASS: configured provider returned {len(explanations)} validated explanation(s) for synthetic case {CASE_ID}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
