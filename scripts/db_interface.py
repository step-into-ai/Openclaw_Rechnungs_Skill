#!/usr/bin/env python3
"""Pluggable DB interface (future extension).

No active DB dependency by default.
Configure in defaults.yml:
- use_db_enrichment: true|false
- db_provider: none|sqlite|postgres|api
- db_dsn: <connection string or api url>
"""

from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def _load_defaults() -> dict:
    path = BASE / "data" / "defaults.yml"
    data = {}
    if not path.exists():
        return data
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        data[k.strip()] = v.strip().strip('"').strip("'")
    return data


def _enabled() -> bool:
    cfg = _load_defaults()
    return str(cfg.get("use_db_enrichment", "false")).lower() == "true"


def get_customer(name: str) -> dict | None:
    """Return optional customer dict: {name, address, email, phone}.

    Placeholder for future providers.
    """
    if not _enabled():
        return None

    provider = _load_defaults().get("db_provider", "none")
    # Extension points intentionally open:
    # - sqlite: query local DB with sqlite3
    # - postgres: psycopg query
    # - api: HTTP lookup endpoint
    if provider in {"sqlite", "postgres", "api"}:
        return None
    return None


def get_article(query: str) -> dict | None:
    """Return optional article dict: {description, unit, unit_price}.

    Placeholder for future providers.
    """
    if not _enabled():
        return None

    provider = _load_defaults().get("db_provider", "none")
    if provider in {"sqlite", "postgres", "api"}:
        return None
    return None
