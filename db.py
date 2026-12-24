"""User accounts data: profiles (username, email) and watchlists, stored in Supabase.

No Streamlit code here, so alerts.py can use it too.
The website talks to Supabase with the secret "service role" key, which only
ever lives on the server (Streamlit secrets / GitHub secrets), never in the browser.
"""

from __future__ import annotations

import re

from storage import ALERT_DAY_OPTIONS, DEFAULT_ALERT_DAYS, MAX_TICKERS, clean_alert_days, clean_tickers

USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_]{3,20}$")
RESERVED_USERNAMES = {"admin", "administrator", "support", "help", "root", "system", "moderator", "staff", "official"}
WEBHOOK_PATTERN = re.compile(
    r"^https://(?:(?:ptb|canary)\.)?discord(?:app)?\.com/api/webhooks/\d+/[A-Za-z0-9_\-]+$"
)
LIST_NAME_PATTERN = re.compile(r"^[A-Za-z0-9 _.&'()!\-]{1,40}$")
MAX_WATCHLISTS = 20
MAX_LIST_NAME = 40
UNIQUE_VIOLATION = "23505"
LESSON_ID_PATTERN = re.compile(r"^[a-z0-9-]{2,60}$")
MAX_HISTORY_ROWS = 2000


class AccountError(Exception):
    """A problem the user should see (for example, 'username taken')."""


# ---------- Validation ----------

def validate_username(username: str) -> str:
    username = (username or "").strip()
    if not USERNAME_PATTERN.match(username):
        raise AccountError("Usernames must be 3-20 characters: letters, numbers and underscores only.")
    if username.lower() in RESERVED_USERNAMES:
        raise AccountError("That username is reserved. Please choose another.")
    return username


def validate_list_name(name: str) -> str:
    name = " ".join((name or "").split())
    if not name:
        raise AccountError("Give the watchlist a name.")
    if len(name) > MAX_LIST_NAME:
        raise AccountError(f"Watchlist names can be at most {MAX_LIST_NAME} characters.")
    if not LIST_NAME_PATTERN.match(name):
        raise AccountError("Watchlist names can use letters, numbers, spaces and - _ . & ' ( ) ! only.")
    return name


def validate_webhook(url: str | None) -> str | None:
    url = (url or "").strip()
    if not url:
        return None
    if not WEBHOOK_PATTERN.match(url):
        raise AccountError("That doesn't look like a Discord webhook URL (https://discord.com/api/webhooks/...).")
    return url


def _is_unique_violation(error: Exception) -> bool:
    return getattr(error, "code", None) == UNIQUE_VIOLATION or "duplicate key" in str(error).lower()


# ---------- Store ----------

class AccountStore:
    def __init__(self, client):
        self.client = client

    @classmethod
    def connect(cls, url: str, service_role_key: str) -> "AccountStore":
        from supabase import create_client
        return cls(create_client(url, service_role_key))

    # Profiles
    def get_profile_by_email(self, email: str) -> dict | None:
        rows = self.client.table("profiles").select("*").eq("email", email.strip().lower()).execute().data
        return rows[0] if rows else None

    def username_available(self, username: str) -> bool:
        rows = (
            self.client.table("profiles").select("id")
            .eq("username_key", username.strip().lower()).execute().data
        )
        return not rows

    def create_profile(self, email: str, username: str) -> dict:
        username = validate_username(username)
        if not self.username_available(username):
            raise AccountError("That username is taken. Please choose another.")
        try:
            rows = self.client.table("profiles").insert(
                {"email": email.strip().lower(), "username": username, "username_key": username.lower()}
            ).execute().data
        except Exception as error:
            if _is_unique_violation(error):
                existing = self.get_profile_by_email(email)
                if existing:
                    return existing
                raise AccountError("That username is taken. Please choose another.") from error
            raise
        profile = rows[0]
        self.create_watchlist(profile["id"], "My watchlist")
        return profile

    def change_username(self, profile_id: str, username: str) -> dict:
        username = validate_username(username)
        rows = self.client.table("profiles").select("id").eq("username_key", username.lower()).execute().data
        if rows and rows[0]["id"] != profile_id:
            raise AccountError("That username is taken. Please choose another.")
        try:
            rows = (
                self.client.table("profiles")
                .update({"username": username, "username_key": username.lower()})
                .eq("id", profile_id).execute().data
            )
        except Exception as error:
            if _is_unique_violation(error):
                raise AccountError("That username is taken. Please choose another.") from error
            raise
        return rows[0] if rows else {}

    def set_discord_webhook(self, profile_id: str, url: str | None) -> None:
        url = validate_webhook(url)
        self.client.table("profiles").update({"discord_webhook": url}).eq("id", profile_id).execute()

    # Watchlists
    def list_watchlists(self, profile_id: str) -> list[dict]:
        rows = (
            self.client.table("watchlists").select("*").eq("profile_id", profile_id)
            .order("created_at").execute().data
        )
        for row in rows:
            row["tickers"] = clean_tickers(row.get("tickers") or [])
            row["alert_days"] = clean_alert_days(row.get("alert_days") or []) or list(DEFAULT_ALERT_DAYS)
        return rows

    def create_watchlist(self, profile_id: str, name: str, tickers=None, alert_days=None) -> dict:
        name = validate_list_name(name)
        existing = self.list_watchlists(profile_id)
        if len(existing) >= MAX_WATCHLISTS:
            raise AccountError(f"You can have up to {MAX_WATCHLISTS} watchlists.")
        if any(w["name"].lower() == name.lower() for w in existing):
            raise AccountError("You already have a watchlist with that name.")
        try:
            rows = self.client.table("watchlists").insert(
                {
                    "profile_id": profile_id,
                    "name": name,
                    "tickers": clean_tickers(tickers or []),
                    "alert_days": clean_alert_days(alert_days or DEFAULT_ALERT_DAYS) or list(DEFAULT_ALERT_DAYS),
                }
            ).execute().data
        except Exception as error:
            if _is_unique_violation(error):
                raise AccountError("You already have a watchlist with that name.") from error
            raise
        return rows[0]

    def update_watchlist(self, profile_id: str, watchlist_id: str, *, name=None, tickers=None, alert_days=None) -> None:
        changes = {}
        if name is not None:
            name = validate_list_name(name)
            others = [w for w in self.list_watchlists(profile_id) if w["id"] != watchlist_id]
            if any(w["name"].lower() == name.lower() for w in others):
                raise AccountError("You already have a watchlist with that name.")
            changes["name"] = name
        if tickers is not None:
            changes["tickers"] = clean_tickers(tickers)
        if alert_days is not None:
            days = clean_alert_days(alert_days)
            if not days:
                raise AccountError("Pick at least one alert time.")
            changes["alert_days"] = days
        if not changes:
            return
        try:
            (self.client.table("watchlists").update(changes)
             .eq("id", watchlist_id).eq("profile_id", profile_id).execute())
        except Exception as error:
            if _is_unique_violation(error):
                raise AccountError("You already have a watchlist with that name.") from error
            raise

    def add_ticker(self, profile_id: str, watchlist_id: str, ticker: str) -> None:
        lists = {w["id"]: w for w in self.list_watchlists(profile_id)}
        if watchlist_id not in lists:
            raise AccountError("Watchlist not found.")
        tickers = lists[watchlist_id]["tickers"]
        if ticker in tickers:
            return
        if len(tickers) >= MAX_TICKERS:
            raise AccountError(f"This watchlist is full ({MAX_TICKERS} stocks).")
        self.update_watchlist(profile_id, watchlist_id, tickers=tickers + [ticker])

    def delete_watchlist(self, profile_id: str, watchlist_id: str) -> None:
        if len(self.list_watchlists(profile_id)) <= 1:
            raise AccountError("You need at least one watchlist.")
        self.client.table("watchlists").delete().eq("id", watchlist_id).eq("profile_id", profile_id).execute()

    # Education: one row per finished quiz
    def record_lesson_attempt(self, profile_id: str, lesson_id: str, score: int, total: int) -> None:
        if not LESSON_ID_PATTERN.match(lesson_id or ""):
            raise AccountError("Unknown lesson.")
        total = int(total)
        score = int(score)
        if not (1 <= total <= 60 and 0 <= score <= total):
            raise AccountError("Invalid quiz score.")
        self.client.table("lesson_attempts").insert(
            {"profile_id": profile_id, "lesson_id": lesson_id, "score": score, "total": total}
        ).execute()

    def lesson_history(self, profile_id: str) -> list[dict]:
        rows = (
            self.client.table("lesson_attempts").select("lesson_id, score, total, created_at")
            .eq("profile_id", profile_id).order("created_at", desc=True).limit(MAX_HISTORY_ROWS).execute().data
        )
        return [r for r in rows if LESSON_ID_PATTERN.match(str(r.get("lesson_id") or ""))]

    # Certificates: one per account, created after passing the final exam
    def get_certificate(self, profile_id: str) -> dict | None:
        rows = self.client.table("certificates").select("*").eq("profile_id", profile_id).execute().data
        return rows[0] if rows else None

    def save_certificate(self, profile_id: str, full_name: str, score: int, total: int) -> dict:
        """Create the certificate, or update the name (and a better score) on an existing one."""
        from certificate import clean_name, new_certificate_id
        try:
            full_name = clean_name(full_name)
        except ValueError as error:
            raise AccountError(str(error)) from error
        score, total = int(score), int(total)
        if not (1 <= total <= 60 and 0 <= score <= total and score * 100 >= total * 85):
            raise AccountError("A passing final exam score is needed for a certificate.")
        existing = self.get_certificate(profile_id)
        if existing:
            changes = {"full_name": full_name}
            if score / total > int(existing["score"]) / max(int(existing["total"]), 1):
                changes.update(score=score, total=total)
            rows = self.client.table("certificates").update(changes).eq("profile_id", profile_id).execute().data
            return rows[0] if rows else {**existing, **changes}
        for _ in range(3):   # retry on the (very unlikely) chance of a duplicate ID
            try:
                rows = self.client.table("certificates").insert({
                    "profile_id": profile_id, "cert_id": new_certificate_id(),
                    "full_name": full_name, "score": score, "total": total,
                }).execute().data
                return rows[0]
            except Exception as error:
                if not _is_unique_violation(error):
                    raise
                existing = self.get_certificate(profile_id)
                if existing:
                    return existing
        raise AccountError("Couldn't create the certificate. Please try again.")

    # Alerts
    def alert_targets(self) -> list[dict]:
        """Every watchlist whose owner has connected a Discord webhook."""
        profiles = (
            self.client.table("profiles").select("id, username, discord_webhook")
            .not_.is_("discord_webhook", "null").execute().data
        )
        profiles = [p for p in profiles if p.get("discord_webhook")]
        if not profiles:
            return []
        by_id = {p["id"]: p for p in profiles}
        lists = (
            self.client.table("watchlists").select("*")
            .in_("profile_id", list(by_id)).execute().data
        )
        targets = []
        for w in lists:
            owner = by_id.get(w["profile_id"])
            if not owner:
                continue
            targets.append(
                {
                    "username": owner["username"],
                    "webhook": owner["discord_webhook"],
                    "watchlist": w["name"],
                    "tickers": clean_tickers(w.get("tickers") or []),
                    "alert_days": clean_alert_days(w.get("alert_days") or []) or list(DEFAULT_ALERT_DAYS),
                }
            )
        return targets


__all__ = [
    "AccountError", "AccountStore", "ALERT_DAY_OPTIONS", "MAX_WATCHLISTS",
    "validate_username", "validate_list_name", "validate_webhook",
]
