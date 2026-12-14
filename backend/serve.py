"""Container entry point that honors the hosting platform's assigned port."""

from __future__ import annotations

import os


def listen_port(environ: dict[str, str] | None = None) -> int:
    values = os.environ if environ is None else environ
    raw_port = values.get("PORT", "10000").strip()
    try:
        port = int(raw_port)
    except ValueError as exc:
        raise ValueError("PORT must be an integer between 1 and 65535.") from exc
    if not 1 <= port <= 65535:
        raise ValueError("PORT must be an integer between 1 and 65535.")
    return port


def main() -> None:
    import uvicorn

    uvicorn.run("backend.app:app", host="0.0.0.0", port=listen_port())


if __name__ == "__main__":
    main()
