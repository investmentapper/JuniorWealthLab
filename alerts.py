"""Sends earnings alerts to Discord for every stock on the watchlist.

Run once a day (GitHub Actions does this automatically, see
.github/workflows/alerts.yml). It checks each stock's next earnings date and
sends an alert when it is exactly 0, 1, 3, 7 or 14 days away, depending on the
settings in watchlist.json.

Test it without sending anything:
    python alerts.py --dry-run

Send real alerts (needs a Discord webhook URL):
    DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..." python alerts.py

If SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are set, it also sends each
account's watchlist alerts to the Discord webhook saved on their Account page.

Send a single test message to check the webhook works:
    python alerts.py --test
"""

from __future__ import annotations

import os
import sys
import time

import requests

from data import get_earnings_dates, get_next_earnings, get_prices, now_market_time
from ml import load_bundle, predict
from model import compute_earnings_moves, current_volatility, expected_move, timing_label, upcoming_features
from sp500 import load_sp500
from storage import load_settings

DISCORD_LIMIT = 2000


def when_text(days_until: int) -> str:
    if days_until == 0:
        return "today"
    if days_until == 1:
        return "tomorrow"
    return f"in {days_until} days"


def build_message(ticker: str, next_ts, days_until: int, forecast: dict | None,
                  model_forecast: dict | None = None) -> str:
    lines = [
        f"**{ticker}** earnings {when_text(days_until)}: "
        f"{next_ts:%a %b %d, %Y} ({timing_label(next_ts)})"
    ]
    if model_forecast:
        parts = []
        if "expected_move" in model_forecast:
            parts.append(f"expected 2-day move ±{model_forecast['expected_move']:.1f}%")
        if "p_beat" in model_forecast:
            parts.append(f"{model_forecast['p_beat']:.0f}% chance of beating estimates")
        if "p_up" in model_forecast:
            parts.append(f"{model_forecast['p_up']:.0f}% chance it's up 2 days later")
        lines.append("Model: " + ", ".join(parts))
    if forecast:
        lines.append(
            f"Last {forecast['n_events']} reports: average 2-day move ±{forecast['baseline']:.1f}%, "
            f"up {forecast['up_share']:.0f}% of the time, largest ±{forecast['largest']:.1f}%"
        )
        if not model_forecast:
            lines.append(
                f"Expected 2-day move: ±{forecast['expected']:.1f}% "
                f"(typical range ±{forecast['low']:.1f}% to ±{forecast['high']:.1f}%)"
            )
    elif not model_forecast:
        lines.append("Not enough earnings history for a forecast yet.")
    return "\n".join(lines)[:DISCORD_LIMIT]


def send_discord(webhook_url: str, text: str) -> None:
    response = requests.post(
        webhook_url, timeout=15, allow_redirects=False,
        json={"content": text[:DISCORD_LIMIT], "username": "Junior Wealth Lab",
              "allowed_mentions": {"parse": []}},  # never ping @everyone
    )
    response.raise_for_status()


def chunk_messages(header: str, parts: list[str]) -> list[str]:
    """Join alert texts into as few Discord messages as possible (2000 characters max each)."""
    messages, current = [], header
    for part in parts:
        candidate = f"{current}\n\n{part}" if current else part
        if len(candidate) <= DISCORD_LIMIT:
            current = candidate
        else:
            if current:
                messages.append(current)
            current = part[:DISCORD_LIMIT]
    if current:
        messages.append(current)
    return messages


def collect_targets() -> list[dict]:
    """Who gets alerts: the owner's watchlist.json, plus every account with a Discord webhook."""
    settings = load_settings()
    targets = [{
        "label": "watchlist.json",
        "webhook": os.environ.get("DISCORD_WEBHOOK_URL", "").strip(),
        "tickers": settings["tickers"],
        "alert_days": settings["alert_days"],
        "owner": True,
    }]
    url = os.environ.get("SUPABASE_URL", "").strip()
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    if url and key:
        try:
            from db import AccountStore
            for target in AccountStore.connect(url, key).alert_targets():
                targets.append({
                    "label": f"{target['username']} / {target['watchlist']}",
                    "webhook": target["webhook"],
                    "tickers": target["tickers"],
                    "alert_days": target["alert_days"],
                    "watchlist": target["watchlist"],
                    "owner": False,
                })
        except Exception as error:
            print(f"Could not load account watchlists ({error}); continuing with watchlist.json only.")
    return targets


def main() -> int:
    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    force_dry_run = "--dry-run" in sys.argv

    if "--test" in sys.argv:
        if not webhook_url:
            print("Set DISCORD_WEBHOOK_URL first.")
            return 1
        send_discord(webhook_url, "Test alert: your earnings alerts are connected.")
        print("Test message sent.")
        return 0

    from db import AccountError, validate_webhook

    targets = collect_targets()
    today = now_market_time().normalize()
    market = get_prices("SPY", "max")
    bundle = load_bundle()
    try:
        companies = load_sp500()
        sectors = dict(zip(companies["symbol"], companies["sector"]))
    except Exception:
        sectors = {}

    next_dates: dict[str, object] = {}
    earnings_cache: dict[str, object] = {}
    messages_cache: dict[tuple, str] = {}

    def next_earnings(ticker):
        if ticker not in next_dates:
            earnings_cache[ticker] = get_earnings_dates(ticker)
            next_dates[ticker] = get_next_earnings(ticker, earnings_cache[ticker])
        return next_dates[ticker]

    def alert_text(ticker, next_ts, days_until):
        key = (ticker, days_until)
        if key not in messages_cache:
            prices = get_prices(ticker, "max")
            moves = compute_earnings_moves(prices, market, earnings_cache[ticker])
            forecast = expected_move(moves, current_volatility(prices))
            features = upcoming_features(prices, market, moves, next_ts, sectors.get(ticker, ""))
            messages_cache[key] = build_message(ticker, next_ts, days_until, forecast, predict(bundle, features))
        return messages_cache[key]

    sent, failed, owner_failed = 0, 0, False
    for target in targets:
        parts = []
        for ticker in target["tickers"]:
            next_ts = next_earnings(ticker)
            if next_ts is None:
                continue
            days_until = int((next_ts.normalize() - today).days)
            if days_until in target["alert_days"]:
                parts.append(alert_text(ticker, next_ts, days_until))
        print(f"{target['label']}: {len(parts)} alert(s)")
        if not parts:
            continue

        header = f"Earnings alerts for **{target['watchlist']}**" if target.get("watchlist") else ""
        webhook = target["webhook"]
        if webhook and not target["owner"]:
            try:
                webhook = validate_webhook(webhook)
            except AccountError:
                print("  skipped: invalid webhook URL")
                continue

        for message in chunk_messages(header, parts):
            if force_dry_run or not webhook:
                print(message + "\n")
                sent += 1
                continue
            try:
                send_discord(webhook, message)
                sent += 1
                time.sleep(1)  # stay well under Discord's rate limit
            except requests.RequestException as error:
                failed += 1
                owner_failed = owner_failed or target["owner"]
                print(f"  failed to send ({error})")

    print(f"\nDone. Messages sent or printed: {sent}. Failed: {failed}.")
    # Only the owner's own alerts make the run fail; a user's broken webhook shouldn't.
    return 1 if owner_failed else 0


if __name__ == "__main__":
    sys.exit(main())
