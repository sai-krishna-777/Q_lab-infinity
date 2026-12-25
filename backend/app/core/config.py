"""Settings read from environment variables. No secrets are required."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]

VERSION = "1.0.0"
MAX_QUBITS = 10
MAX_OPS = 500
MAX_SHOTS = 100_000
MAX_BODY_BYTES = 256 * 1024


def _path(value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else (BACKEND_DIR / path).resolve()


@dataclass(frozen=True)
class Settings:
    allowed_origins: tuple[str, ...]
    database_path: Path
    frontend_dist: Path


def _origin(value: str) -> str:
    """Normalise an origin; a bare hostname is assumed to be HTTPS."""
    value = value.strip().rstrip("/")
    return value if "://" in value or value == "*" else f"https://{value}"


def load_settings() -> Settings:
    origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    return Settings(
        allowed_origins=tuple(_origin(o) for o in origins.split(",") if o.strip()),
        database_path=_path(os.getenv("DATABASE_PATH", "data/qlab.db")),
        frontend_dist=_path(os.getenv("FRONTEND_DIST", "../frontend/dist")),
    )
