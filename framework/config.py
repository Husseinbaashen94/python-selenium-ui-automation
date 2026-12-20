"""Run settings. Priority: command-line flag, environment variable, .env file, default."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

BROWSERS = ("chrome", "firefox", "edge")

_DEFAULTS = {
    "BASE_URL": "https://www.saucedemo.com",
    "BROWSER": "chrome",
    "HEADLESS": "true",
    "TIMEOUT_SECONDS": "10",
    "REMOTE_URL": "",
}


@dataclass(frozen=True)
class Settings:
    base_url: str
    browser: str
    headless: bool
    timeout: float
    remote_url: str | None


def load_settings(*sources: Mapping[str, str | None]) -> Settings:
    """Build settings from sources in priority order. Blank values count as not set."""

    def get(name: str) -> str:
        for source in (*sources, _DEFAULTS):
            value = (source.get(name) or "").strip()
            if value:
                return value
        return ""

    browser = get("BROWSER").lower()
    if browser not in BROWSERS:
        raise ValueError(f"Unsupported BROWSER '{browser}'. Use one of: {', '.join(BROWSERS)}.")

    headless = get("HEADLESS").lower()
    if headless not in ("true", "false"):
        raise ValueError(f"HEADLESS must be 'true' or 'false', not '{headless}'.")

    raw_timeout = get("TIMEOUT_SECONDS")
    try:
        timeout = float(raw_timeout)
    except ValueError:
        timeout = 0
    if not 0 < timeout < float("inf"):
        raise ValueError(f"TIMEOUT_SECONDS must be a positive number, not '{raw_timeout}'.")

    return Settings(
        base_url=get("BASE_URL").rstrip("/"),
        browser=browser,
        headless=headless == "true",
        timeout=timeout,
        remote_url=get("REMOTE_URL") or None,
    )
