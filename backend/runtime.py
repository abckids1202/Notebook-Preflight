"""Validated runtime configuration for local and hosted synthetic-demo modes."""

from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import urlsplit


class RuntimeConfigurationError(ValueError):
    pass


@dataclass(frozen=True)
class RuntimeSettings:
    mode: str = "local"
    allowed_hosts: tuple[str, ...] = ("127.0.0.1", "localhost")
    public_origin: str | None = None
    invite_signing_key: bytes | None = None
    max_concurrent_reviews: int = 4

    @property
    def hosted(self) -> bool:
        return self.mode == "hosted"

    @classmethod
    def from_environment(cls) -> "RuntimeSettings":
        mode = os.getenv("NOTEBOOK_PREFLIGHT_MODE", "local").strip().lower()
        if mode not in {"local", "hosted"}:
            raise RuntimeConfigurationError("NOTEBOOK_PREFLIGHT_MODE must be local or hosted.")
        try:
            concurrency = int(os.getenv("NOTEBOOK_PREFLIGHT_MAX_CONCURRENT_REVIEWS", "4"))
        except ValueError as exc:
            raise RuntimeConfigurationError("The review concurrency limit must be an integer.") from exc
        if not 1 <= concurrency <= 32:
            raise RuntimeConfigurationError("The review concurrency limit must be between 1 and 32.")
        if mode == "local":
            return cls(max_concurrent_reviews=concurrency)

        hosts = tuple(sorted({part.strip().lower().split(":", 1)[0] for part in os.getenv("NOTEBOOK_PREFLIGHT_ALLOWED_HOSTS", "").split(",") if part.strip()}))
        origin = os.getenv("NOTEBOOK_PREFLIGHT_PUBLIC_ORIGIN", "").strip().rstrip("/")
        key_text = os.getenv("NOTEBOOK_PREFLIGHT_INVITE_SIGNING_KEY", "")
        parsed = urlsplit(origin)
        if not hosts:
            raise RuntimeConfigurationError("Hosted mode requires NOTEBOOK_PREFLIGHT_ALLOWED_HOSTS.")
        if parsed.scheme != "https" or not parsed.hostname or parsed.path or parsed.query or parsed.fragment or parsed.port not in (None, 443):
            raise RuntimeConfigurationError("Hosted mode requires an HTTPS origin without a path.")
        if parsed.hostname.lower() not in hosts:
            raise RuntimeConfigurationError("The public origin host must be present in NOTEBOOK_PREFLIGHT_ALLOWED_HOSTS.")
        key = key_text.encode("utf-8")
        if len(key) < 32:
            raise RuntimeConfigurationError("Hosted mode requires a signing key of at least 32 bytes.")
        return cls(
            mode="hosted",
            allowed_hosts=hosts,
            public_origin=origin,
            invite_signing_key=key,
            max_concurrent_reviews=concurrency,
        )
