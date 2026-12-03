"""FastAPI application bound for local use; notebook cells are never executed."""

from __future__ import annotations

import ipaddress
import json
import os
import re
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from backend.ai_provider import AIConfig, AIProvider, OpenAICompatibleProvider, eligible_findings
from backend.checks import PROFILE, SyntheticProfile, run_checks


ROOT = Path(__file__).resolve().parents[1]
CORPUS_DIR = ROOT / "benchmarks" / "synthetic-v2"
MAX_BODY_BYTES = 8 * 1024 * 1024
ALLOWED_ORIGINS = [
    "http://127.0.0.1:5173", "http://localhost:5173",
    "http://127.0.0.1:8000", "http://localhost:8000",
]
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}


class BodyLimitMiddleware:
    """Buffer a small request body and reject oversized bodies before JSON parsing."""

    def __init__(self, app: ASGIApp, limit: int = MAX_BODY_BYTES) -> None:
        self.app = app
        self.limit = limit

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope.get("path") != "/api/review":
            await self.app(scope, receive, send)
            return
        length = 0
        for key, value in scope.get("headers", []):
            if key.lower() == b"content-length":
                try:
                    length = int(value)
                except ValueError:
                    length = self.limit + 1
                break
        if length > self.limit:
            await self._too_large(scope, receive, send)
            return
        chunks: list[bytes] = []
        received = 0
        more_body = True
        while more_body:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            received += len(chunk)
            if received > self.limit:
                await self._too_large(scope, receive, send)
                return
            chunks.append(chunk)
            more_body = message.get("more_body", False)
        body = b"".join(chunks)
        sent = False

        async def replay() -> Message:
            nonlocal sent
            if sent:
                return {"type": "http.request", "body": b"", "more_body": False}
            sent = True
            return {"type": "http.request", "body": body, "more_body": False}

        await self.app(scope, replay, send)

    @staticmethod
    async def _too_large(scope: Scope, receive: Receive, send: Send) -> None:
        response = JSONResponse({"detail": "Request exceeds the local 8 MB limit."}, status_code=413)
        await response(scope, receive, send)


class LoopbackOnlyMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        client_host = (scope.get("client") or ("", 0))[0]
        try:
            if not ipaddress.ip_address(client_host).is_loopback:
                await JSONResponse({"detail": "Notebook Preflight accepts local loopback requests only."}, status_code=403)(scope, receive, send)
                return
        except ValueError:
            await JSONResponse({"detail": "Notebook Preflight accepts local loopback requests only."}, status_code=403)(scope, receive, send)
            return
        host = ""
        origin = ""
        for key, value in scope.get("headers", []):
            if key.lower() == b"host":
                host = value.decode("latin-1").split(":", 1)[0].strip("[]").lower()
            elif key.lower() == b"origin":
                origin = value.decode("latin-1")
        if host and host not in ALLOWED_HOSTS:
            await JSONResponse({"detail": "Unrecognized local Host header."}, status_code=403)(scope, receive, send)
            return
        if origin and origin not in ALLOWED_ORIGINS:
            await JSONResponse({"detail": "Unrecognized local browser origin."}, status_code=403)(scope, receive, send)
            return
        await self.app(scope, receive, send)


class ReviewRequest(BaseModel):
    profile_id: str = Field(default=PROFILE.profile_id, max_length=80)
    fixture_case_id: str | None = Field(default=None, pattern=r"^SYN-\d{3}$")
    notebook_name: str = Field(min_length=1, max_length=180)
    notebook_text: str
    submission_name: str | None = Field(default=None, max_length=180)
    submission_text: str | None = None
    available_files: list[str] | None = Field(default=None, max_length=100)
    ai_opt_in: bool = False


def _profile_from_fixture(data: dict[str, Any]) -> SyntheticProfile:
    schema = data.get("output_schema") or {}
    return SyntheticProfile(
        profile_id=str(data.get("profile_id", PROFILE.profile_id)),
        version=str(data.get("version", PROFILE.version)),
        last_reviewed=str(data.get("last_reviewed", PROFILE.last_reviewed)),
        name=str(data.get("name", PROFILE.name)),
        source_type="synthetic",
        source_note="Fictional requirements for local technical testing; not an official competition profile.",
        expected_output_filename=str(data.get("expected_output_filename", PROFILE.expected_output_filename)),
        expected_output_path=str(data.get("expected_output_path", PROFILE.expected_output_path)),
        required_columns=tuple(schema.get("columns", [])),
        schema_defined=bool(data.get("output_schema")),
        expected_row_count=data.get("expected_row_count"),
        reference_ids=tuple(data["expected_ids"]) if data.get("expected_ids") is not None else None,
        unique_ids=bool(data.get("unique_ids", True)),
        ordered_ids=bool(data.get("ordered_ids", False)),
        required_files=tuple(data.get("required_files", [])),
        internet_allowed=data.get("network_allowed"),
        installation_allowed=data.get("installation_allowed"),
        working_directory=data.get("working_directory"),
        allowed_packages=tuple(data.get("allowed_packages") or []),
        profile_conflicts=tuple(data.get("conflicts") or []),
        execution_record=data.get("execution_record"),
    )


def _read_manifest() -> dict[str, Any]:
    return json.loads((CORPUS_DIR / "manifest.json").read_text(encoding="utf-8"))


def _fixture_record(case_id: str) -> tuple[dict[str, Any], Path]:
    if not re.fullmatch(r"SYN-\d{3}", case_id):
        raise ValueError("Synthetic fixture ID is invalid.")
    manifest = _read_manifest()
    record = next((row for row in manifest["cases"] if row["case_id"] == case_id), None)
    if record is None:
        raise FileNotFoundError("Synthetic fixture was not found.")
    folder = (CORPUS_DIR / record["case_path"]).resolve()
    if CORPUS_DIR.resolve() not in folder.parents:
        raise ValueError("Synthetic fixture path is outside the corpus.")
    return record, folder


def _fixture_files(record: dict[str, Any]) -> list[str]:
    excluded = {"notebook.ipynb", "profile.json", "case.json", "expected.json"}
    return [path.replace("\\", "/") for path in record.get("inputs", []) if path not in excluded]


def create_app(ai_provider: AIProvider | None = None) -> FastAPI:
    app = FastAPI(title="Notebook Preflight", docs_url=None, redoc_url=None, openapi_url=None)
    built_assets = ROOT / "frontend" / "dist" / "assets"
    if built_assets.is_dir():
        app.mount("/assets", StaticFiles(directory=built_assets), name="assets")
    configured_provider: AIProvider | None = ai_provider
    if configured_provider is None:
        config = AIConfig.from_environment()
        if config is not None:
            configured_provider = OpenAICompatibleProvider(config)
    app.state.ai_provider = configured_provider
    app.add_middleware(BodyLimitMiddleware)
    app.add_middleware(LoopbackOnlyMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
        allow_credentials=False,
    )

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {"ok": True, "ai_configured": app.state.ai_provider is not None}

    @app.get("/api/profile")
    def profile() -> dict[str, Any]:
        return {
            "profile_id": PROFILE.profile_id,
            "version": PROFILE.version,
            "last_reviewed": PROFILE.last_reviewed,
            "name": PROFILE.name,
            "source_type": "synthetic",
            "source_note": PROFILE.source_note,
            "working_directory": PROFILE.working_directory,
            "expected_output_filename": PROFILE.expected_output_filename,
            "expected_output_path": PROFILE.expected_output_path,
            "required_columns": list(PROFILE.required_columns),
            "expected_row_count": PROFILE.expected_row_count,
            "reference_ids_supplied": PROFILE.reference_ids is not None,
            "required_files": list(PROFILE.required_files),
            "internet_allowed": PROFILE.internet_allowed,
            "installation_allowed": PROFILE.installation_allowed,
        }

    @app.get("/api/fixtures")
    def fixtures() -> dict[str, Any]:
        manifest = _read_manifest()
        return {
            "cases": [
                {"case_id": row["case_id"], "title": row["title"], "family": row["family"]}
                for row in manifest["cases"]
            ]
        }

    @app.get("/api/fixtures/{case_id}")
    def fixture(case_id: str) -> dict[str, Any]:
        try:
            record, folder = _fixture_record(case_id)
            notebook = (folder / "notebook.ipynb").read_text(encoding="utf-8")
            profile_data = json.loads((folder / "profile.json").read_text(encoding="utf-8"))
            fixture_profile = _profile_from_fixture(profile_data)
            output_name = None
            output_text = None
            for relative in _fixture_files(record):
                path = (folder / relative).resolve()
                if CORPUS_DIR.resolve() not in path.parents:
                    continue
                if path.suffix.lower() == ".csv" and "outputs" in path.parts:
                    output_name = path.name
                    output_text = path.read_text(encoding="utf-8")
                    break
            return {
                "case_id": record["case_id"],
                "title": record["title"],
                "profile_id": profile_data.get("profile_id", PROFILE.profile_id),
                "profile_version": profile_data.get("version", PROFILE.version),
                "profile": {
                    "profile_id": fixture_profile.profile_id,
                    "version": fixture_profile.version,
                    "last_reviewed": fixture_profile.last_reviewed,
                    "name": fixture_profile.name,
                    "source_type": "synthetic",
                    "source_note": fixture_profile.source_note,
                    "expected_output_filename": fixture_profile.expected_output_filename,
                    "expected_output_path": fixture_profile.expected_output_path,
                    "required_columns": list(fixture_profile.required_columns),
                    "schema_defined": fixture_profile.schema_defined,
                    "expected_row_count": fixture_profile.expected_row_count,
                    "reference_ids_supplied": fixture_profile.reference_ids is not None,
                    "required_files": list(fixture_profile.required_files),
                    "internet_allowed": fixture_profile.internet_allowed,
                    "installation_allowed": fixture_profile.installation_allowed,
                    "working_directory": fixture_profile.working_directory,
                },
                "notebook_name": "notebook.ipynb",
                "notebook_text": notebook,
                "submission_name": output_name,
                "submission_text": output_text,
                "available_files": _fixture_files(record),
            }
        except (ValueError, FileNotFoundError):
            return JSONResponse({"detail": "Synthetic fixture was not found."}, status_code=404)

    @app.post("/api/review")
    def review(payload: ReviewRequest) -> Any:
        selected_profile = PROFILE
        if payload.fixture_case_id:
            try:
                _, folder = _fixture_record(payload.fixture_case_id)
                profile_data = json.loads((folder / "profile.json").read_text(encoding="utf-8"))
                selected_profile = _profile_from_fixture(profile_data)
            except (ValueError, FileNotFoundError, json.JSONDecodeError):
                return JSONResponse({"detail": "Synthetic fixture profile was not found."}, status_code=404)
        if payload.profile_id != selected_profile.profile_id:
            return JSONResponse({"detail": "Unsupported profile. Choose PROFILE-SYN-001."}, status_code=400)
        if len(payload.notebook_text.encode("utf-8", errors="replace")) > 2 * 1024 * 1024:
            return JSONResponse({"detail": "The notebook exceeds the 2 MB limit."}, status_code=413)
        if payload.submission_text and len(payload.submission_text.encode("utf-8", errors="replace")) > 2 * 1024 * 1024:
            return JSONResponse({"detail": "The submission CSV exceeds the 2 MB limit."}, status_code=413)
        result = run_checks(
            notebook_text=payload.notebook_text,
            notebook_name=payload.notebook_name,
            submission_text=payload.submission_text,
            submission_name=payload.submission_name,
            available_files=payload.available_files,
            profile=selected_profile,
        )
        error_status_code = result.get("error_status_code")
        if error_status_code:
            return JSONResponse({"detail": result["error"]}, status_code=error_status_code)
        ai_status = "not_requested"
        provider = app.state.ai_provider
        if payload.ai_opt_in:
            if provider is None:
                ai_status = "not_configured"
            elif not eligible_findings(result["findings"]):
                ai_status = "no_eligible_findings"
            else:
                ai_status = "unavailable"
                try:
                    explanations = provider.explain(result["findings"])
                    by_id = {item["finding_id"]: item for item in explanations}
                    for finding in result["findings"]:
                        item = by_id.get(finding["id"])
                        if item:
                            finding["ai_explanation"] = item["explanation"]
                            finding["ai_priority"] = item["priority"]
                            finding["ai_citations"] = item["citations"]
                    if explanations:
                        ai_status = "added"
                except Exception:
                    # Provider errors are deliberately generic; never log request or key.
                    ai_status = "unavailable"
        result["ai_status"] = ai_status
        result["notebook_executed"] = False
        result["customer_validation_evidence"] = False
        return result

    @app.get("/")
    def frontend() -> Any:
        index = ROOT / "frontend" / "dist" / "index.html"
        if index.exists():
            return FileResponse(index)
        return JSONResponse({"detail": "Frontend build not found. Run npm run build in frontend/ or use the Vite development server."}, status_code=404)

    return app


app = create_app()

