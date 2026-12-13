"""Bounded load runner for the bundled synthetic SYN-001 fixture only.

The default target is loopback. Remote targets require explicit opt-in and a
short-lived test invite supplied through NOTEBOOK_PREFLIGHT_TEST_INVITE.
Notebook files are sent as JSON data and are never executed by this tool.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import ipaddress
import json
import os
import statistics
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "benchmarks" / "synthetic-v2"
FIXTURE_ID = "SYN-001"
MAX_CONCURRENCY = 32
MAX_DURATION_SECONDS = 1800
MAX_REQUESTS_PER_SECOND = 100
REQUEST_TIMEOUT_SECONDS = 15


class NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Keep Authorization headers from crossing a redirect boundary."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        return None


class RequestPacer:
    """Cap aggregate request starts and avoid catch-up bursts after slow work."""

    def __init__(self, requests_per_second: int) -> None:
        self.interval = 1 / requests_per_second
        self.next_start = time.monotonic()
        self.lock = threading.Lock()

    def wait_for_slot(self, stop_at: float) -> bool:
        with self.lock:
            now = time.monotonic()
            scheduled = max(self.next_start, now)
            if scheduled >= stop_at:
                return False
            self.next_start = scheduled + self.interval
        delay = scheduled - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        return time.monotonic() < stop_at


def _is_loopback(hostname: str) -> bool:
    if hostname.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(hostname).is_loopback
    except ValueError:
        return False


def validate_target(url: str, *, allow_hosted: bool, confirm_synthetic_only: bool, invite: str) -> str:
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Target must be an absolute HTTP(S) origin.")
    if parsed.username or parsed.password or parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
        raise ValueError("Target must be an origin without credentials, path, query, or fragment.")
    is_local = _is_loopback(parsed.hostname)
    if not is_local and not allow_hosted:
        raise ValueError("Remote targets require --allow-hosted and --confirm-synthetic-only.")
    if allow_hosted:
        if not confirm_synthetic_only:
            raise ValueError("Hosted targets require --confirm-synthetic-only.")
        if parsed.scheme != "https":
            raise ValueError("Hosted targets must use HTTPS with normal certificate validation.")
        if not invite:
            raise ValueError("Hosted targets require NOTEBOOK_PREFLIGHT_TEST_INVITE.")
    return urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, "", "", "")).rstrip("/")


def _load_local_fixture() -> dict[str, Any]:
    manifest = json.loads((CORPUS / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("synthetic_only") is not True:
        raise ValueError("The bundled corpus is not marked synthetic-only.")
    record = next((item for item in manifest.get("cases", []) if item.get("case_id") == FIXTURE_ID), None)
    if record is None:
        raise ValueError("The synthetic load fixture is missing from the manifest.")
    folder = (CORPUS / record["case_path"]).resolve()
    if CORPUS.resolve() not in folder.parents:
        raise ValueError("The synthetic fixture path is outside the corpus.")
    profile_path = folder / "profile.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    output_path = (folder / profile["expected_output_path"]).resolve()
    if folder not in output_path.parents or not output_path.is_file():
        raise ValueError("The synthetic fixture output is missing or outside its case folder.")
    available_files = [
        path.replace("\\", "/")
        for path in record.get("inputs", [])
        if path not in {"notebook.ipynb", "profile.json", "case.json", "expected.json"}
    ]
    return {
        "case_id": FIXTURE_ID,
        "profile_id": profile["profile_id"],
        "notebook_name": "notebook.ipynb",
        "notebook_text": (folder / "notebook.ipynb").read_text(encoding="utf-8"),
        "submission_name": output_path.name,
        "submission_text": output_path.read_text(encoding="utf-8"),
        "available_files": available_files,
    }


def _request_json(opener: urllib.request.OpenerDirector, method: str, url: str, token: str, body: dict[str, Any] | None = None) -> tuple[int, dict[str, Any]]:
    data = None if body is None else json.dumps(body, separators=(",", ":")).encode("utf-8")
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with opener.open(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            response_body = response.read()
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
        error.close()
        return status, {}
    parsed = json.loads(response_body) if response_body else {}
    if not isinstance(parsed, dict):
        raise ValueError("The service returned a non-object JSON response.")
    return status, parsed


def _preflight(opener: urllib.request.OpenerDirector, base_url: str, token: str, fixture: dict[str, Any], hosted: bool) -> None:
    status, health = _request_json(opener, "GET", f"{base_url}/api/health", token, None)
    if status != 200 or health.get("ok") is not True:
        raise ValueError("Health preflight failed.")
    if hosted and health.get("ai_configured") is not False:
        raise ValueError("Hosted preflight did not confirm AI is disabled.")

    status, profile = _request_json(opener, "GET", f"{base_url}/api/profile", token, None)
    if status != 200 or profile.get("profile_id") != fixture["profile_id"]:
        raise ValueError("Profile preflight failed.")
    if hosted and (profile.get("deployment_mode") != "hosted" or profile.get("official_profile_ready") is not False):
        raise ValueError("Target is not the expected synthetic-only hosted mode.")

    status, remote_fixture = _request_json(opener, "GET", f"{base_url}/api/fixtures/{FIXTURE_ID}", token, None)
    if status != 200:
        raise ValueError("Fixture preflight failed.")
    for key in ("case_id", "profile_id", "notebook_name", "notebook_text", "submission_name", "submission_text", "available_files"):
        if remote_fixture.get(key) != fixture[key]:
            raise ValueError("Target fixture differs from the locally bundled SYN-001 corpus.")


def _percentile(values: list[float], fraction: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int(len(ordered) * fraction + 0.999999) - 1))
    return ordered[index]


def run_load(base_url: str, fixture: dict[str, Any], token: str, concurrency: int, duration_seconds: int, requests_per_second: int, hosted: bool) -> dict[str, Any]:
    opener = urllib.request.build_opener(NoRedirectHandler())
    payload = {
        "profile_id": fixture["profile_id"],
        "fixture_case_id": FIXTURE_ID,
        "notebook_name": fixture["notebook_name"],
        "notebook_text": fixture["notebook_text"],
        "submission_name": fixture["submission_name"],
        "submission_text": fixture["submission_text"],
        "available_files": fixture["available_files"],
        "ai_opt_in": False,
    }
    _preflight(opener, base_url, token, fixture, hosted=hosted)
    status, warmup = _request_json(opener, "POST", f"{base_url}/api/review", token, payload)
    if status != 200 or warmup.get("notebook_executed") is not False:
        raise ValueError("Synthetic review warm-up failed or reported notebook execution.")

    stop_at = time.monotonic() + duration_seconds
    latency_ms: list[float] = []
    status_counts: dict[str, int] = {}
    invalid_results = 0
    transport_errors = 0
    metrics_lock = threading.Lock()
    pacer = RequestPacer(requests_per_second)

    def worker() -> None:
        nonlocal invalid_results, transport_errors
        while time.monotonic() < stop_at:
            if not pacer.wait_for_slot(stop_at):
                break
            started = time.perf_counter()
            try:
                code, response = _request_json(opener, "POST", f"{base_url}/api/review", token, payload)
                with metrics_lock:
                    latency_ms.append((time.perf_counter() - started) * 1000)
                    key = str(code)
                    status_counts[key] = status_counts.get(key, 0) + 1
                    if code != 200 or response.get("notebook_executed") is not False:
                        invalid_results += 1
            except (OSError, TimeoutError, ValueError, urllib.error.URLError):
                with metrics_lock:
                    latency_ms.append((time.perf_counter() - started) * 1000)
                    status_counts["transport_or_response_error"] = status_counts.get("transport_or_response_error", 0) + 1
                    transport_errors += 1

    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = [executor.submit(worker) for _ in range(concurrency)]
        for future in futures:
            future.result()

    failures = sum(count for code, count in status_counts.items() if code != "200")
    return {
        "target_origin": base_url,
        "fixture_id": FIXTURE_ID,
        "concurrency": concurrency,
        "requests_per_second_limit": requests_per_second,
        "duration_seconds": duration_seconds,
        "requests": len(latency_ms),
        "status_counts": status_counts,
        "failure_percent": round((failures / len(latency_ms) * 100), 3) if latency_ms else None,
        "p50_ms": round(statistics.median(latency_ms), 2) if latency_ms else None,
        "p95_ms": round(_percentile(latency_ms, 0.95), 2) if latency_ms else None,
        "max_ms": round(max(latency_ms), 2) if latency_ms else None,
        "invalid_results": invalid_results,
        "transport_or_response_errors": transport_errors,
        "ai_opt_in": False,
        "notebook_executed": False,
        "memory_headroom": "Measure separately in provider or container metrics.",
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Load-test only the locally bundled synthetic SYN-001 fixture.")
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="Service origin; loopback is the safe default.")
    parser.add_argument("--concurrency", type=int, default=4, help="Number of simultaneous synthetic review workers (1-32).")
    parser.add_argument("--duration-seconds", type=int, default=60, help="Run duration (1-1800 seconds; use 1800 for the staging gate).")
    parser.add_argument("--requests-per-second", type=int, default=4, help="Maximum aggregate request start rate (1-100).")
    parser.add_argument("--allow-hosted", action="store_true", help="Explicitly allow a non-loopback HTTPS service target.")
    parser.add_argument("--confirm-synthetic-only", action="store_true", help="Confirm the remote load uses only the bundled SYN-001 fixture.")
    args = parser.parse_args(argv)
    if not 1 <= args.concurrency <= MAX_CONCURRENCY:
        parser.error(f"--concurrency must be between 1 and {MAX_CONCURRENCY}.")
    if not 1 <= args.duration_seconds <= MAX_DURATION_SECONDS:
        parser.error(f"--duration-seconds must be between 1 and {MAX_DURATION_SECONDS}.")
    if not 1 <= args.requests_per_second <= MAX_REQUESTS_PER_SECOND:
        parser.error(f"--requests-per-second must be between 1 and {MAX_REQUESTS_PER_SECOND}.")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    invite = os.environ.get("NOTEBOOK_PREFLIGHT_TEST_INVITE", "")
    try:
        base_url = validate_target(
            args.url,
            allow_hosted=args.allow_hosted,
            confirm_synthetic_only=args.confirm_synthetic_only,
            invite=invite,
        )
        fixture = _load_local_fixture()
        result = run_load(base_url, fixture, invite if args.allow_hosted else "", args.concurrency, args.duration_seconds, args.requests_per_second, hosted=args.allow_hosted)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(json.dumps({"error": str(error)}))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0 if result["requests"] > 0 and result["invalid_results"] == 0 and result["transport_or_response_errors"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
