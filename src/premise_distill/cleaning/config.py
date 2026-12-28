"""Loading and validation of ``config/cleaning.yaml``."""

from __future__ import annotations

import re
from pathlib import Path

try:  # PyYAML is an optional dependency declared in pyproject.toml
    import yaml
except ImportError:  # pragma: no cover - exercised only without PyYAML
    yaml = None

REQUIRED_KEYS = (
    "min_chars",
    "max_segments_per_chunk",
    "max_chunk_chars",
    "chitchat_patterns",
    "boilerplate",
    "term_aliases",
)


class CleaningConfigError(ValueError):
    """Raised when the cleaning config is missing or malformed."""


def load_config(path: str | Path) -> dict:
    """Load and validate the cleaning config mapping."""
    config_path = Path(path)
    if not config_path.is_file():
        raise CleaningConfigError(f"cleaning config not found: {config_path}")
    if yaml is None:
        raise CleaningConfigError("PyYAML is required to load the cleaning config")
    data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise CleaningConfigError("cleaning config must be a YAML mapping")
    missing = [key for key in REQUIRED_KEYS if key not in data]
    if missing:
        raise CleaningConfigError(f"cleaning config missing keys: {', '.join(missing)}")
    return data


def compile_boilerplate(cfg: dict) -> list[re.Pattern]:
    """Compile the boilerplate line patterns configured for ``text_index``."""
    patterns: list[re.Pattern] = []
    boilerplate = cfg.get("boilerplate")
    if isinstance(boilerplate, dict):
        candidates = []
        for key in ("line_patterns", "notion_line_patterns"):
            value = boilerplate.get(key)
            if isinstance(value, list):
                candidates.extend(value)
    elif isinstance(boilerplate, list):
        candidates = boilerplate
    else:
        candidates = []
    for pattern in candidates:
        if isinstance(pattern, str) and pattern:
            patterns.append(re.compile(pattern))
    return patterns


def compile_low_info(cfg: dict) -> tuple[re.Pattern, re.Pattern]:
    """Compile the pure-symbol and pure-URL low-information regexes."""
    low_info = cfg.get("low_info")
    pure_symbols = r"^[\W_]+$"
    pure_url = r"^(?:https?://|www\.)\S+$"
    if isinstance(low_info, dict):
        if isinstance(low_info.get("pure_symbols"), str):
            pure_symbols = low_info["pure_symbols"]
        if isinstance(low_info.get("pure_url"), str):
            pure_url = low_info["pure_url"]
    return re.compile(pure_symbols), re.compile(pure_url)


def chitchat_patterns(cfg: dict) -> list[str]:
    """Return the configured chitchat substrings (non-empty strings only)."""
    raw = cfg.get("chitchat_patterns")
    if not isinstance(raw, list):
        return []
    return [str(item) for item in raw if isinstance(item, str) and item]
