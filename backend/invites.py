"""Short-lived, account-free review invitations for hosted demo access."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from urllib.parse import urlsplit


MAX_INVITE_TTL_SECONDS = 24 * 60 * 60
MAX_TOKEN_LENGTH = 2048


class InvalidInvite(ValueError):
    pass


def _b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _b64decode(value: str) -> bytes:
    try:
        return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
    except Exception as exc:
        raise InvalidInvite("Invalid invitation.") from exc


def create_invite(signing_key: bytes, public_origin: str, *, now: int | None = None, ttl_seconds: int = MAX_INVITE_TTL_SECONDS) -> str:
    if len(signing_key) < 32:
        raise ValueError("Invitation signing key must be at least 32 bytes.")
    origin = urlsplit(public_origin)
    if origin.scheme != "https" or not origin.netloc or origin.path or origin.query or origin.fragment:
        raise ValueError("Invitation origin must be an HTTPS origin without a path.")
    if not 1 <= ttl_seconds <= MAX_INVITE_TTL_SECONDS:
        raise ValueError("Invitation lifetime must be between 1 second and 24 hours.")
    issued = int(time.time()) if now is None else int(now)
    payload = json.dumps(
        {"v": 1, "aud": "notebook-preflight-review", "scope": "review", "iat": issued, "exp": issued + ttl_seconds, "nonce": _b64encode(secrets.token_bytes(12))},
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    encoded = _b64encode(payload)
    signature = _b64encode(hmac.new(signing_key, encoded.encode("ascii"), hashlib.sha256).digest())
    return f"v1.{encoded}.{signature}"


def verify_invite(token: str, signing_key: bytes, *, now: int | None = None) -> bool:
    if not token or len(token) > MAX_TOKEN_LENGTH or len(signing_key) < 32:
        raise InvalidInvite("Invalid or expired invitation link.")
    try:
        version, encoded, supplied_signature = token.split(".")
    except ValueError as exc:
        raise InvalidInvite("Invalid or expired invitation link.") from exc
    if version != "v1":
        raise InvalidInvite("Invalid or expired invitation link.")
    expected_signature = _b64encode(hmac.new(signing_key, encoded.encode("ascii"), hashlib.sha256).digest())
    if not hmac.compare_digest(supplied_signature, expected_signature):
        raise InvalidInvite("Invalid or expired invitation link.")
    try:
        payload = json.loads(_b64decode(encoded))
        issued = int(payload["iat"])
        expires = int(payload["exp"])
        current = int(time.time()) if now is None else int(now)
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise InvalidInvite("Invalid or expired invitation link.") from exc
    if (
        not isinstance(payload, dict)
        or payload.get("v") != 1
        or payload.get("aud") != "notebook-preflight-review"
        or payload.get("scope") != "review"
        or expires <= current
        or issued > current + 60
        or expires <= issued
        or expires - issued > MAX_INVITE_TTL_SECONDS
        or not isinstance(payload.get("nonce"), str)
    ):
        raise InvalidInvite("Invalid or expired invitation link.")
    return True
