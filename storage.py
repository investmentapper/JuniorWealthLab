"""Saves and loads the watchlist and alert settings (watchlist.json)."""

from __future__ import annotations

import json
import re
from pathlib import Path

SETTINGS_PATH = Path(__file__).parent / "watchlist.json"
DEFAULT_TICKERS = ["AAPL", "NVDA", "TSLA"]
DEFAULT_ALERT_DAYS = [1, 7]
ALERT_DAY_OPTIONS = [0, 1, 3, 7, 14]
MAX_TICKERS = 50
TICKER_PATTERN = re.compile(r"^[A-Z0-9][A-Z0-9.\-]{0,9}$")


def clean_tickers(values) -> list[str]:
    """Uppercase, remove invalid symbols and duplicates, keep order."""
    seen, tickers = set(), []
    for value in values:
        ticker = str(value).upper().strip()
        if ticker and TICKER_PATTERN.match(ticker) and ticker not in seen:
            seen.add(ticker)
            tickers.append(ticker)
    return tickers[:MAX_TICKERS]


def clean_alert_days(values) -> list[int]:
    days = set()
    for value in values:
        try:
            day = int(value)
        except (TypeError, ValueError):
            continue
        if day in ALERT_DAY_OPTIONS:
            days.add(day)
    return sorted(days)


def load_settings() -> dict:
    try:
        data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}

    tickers = clean_tickers(data.get("tickers", DEFAULT_TICKERS) or [])
    alert_days = clean_alert_days(data.get("alert_days", DEFAULT_ALERT_DAYS) or [])
    return {
        "tickers": tickers,
        "alert_days": alert_days or list(DEFAULT_ALERT_DAYS),
    }


def save_settings(tickers, alert_days) -> dict:
    settings = {
        "tickers": clean_tickers(tickers),
        "alert_days": clean_alert_days(alert_days) or list(DEFAULT_ALERT_DAYS),
    }
    SETTINGS_PATH.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    return settings
