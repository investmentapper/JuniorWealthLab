"""Security helpers: rate limiting, password rules, safe text and links, and security logging.

No Streamlit code here, so it can be tested on its own.
"""

from __future__ import annotations

import html
import json
import re
import threading
import time
from collections import defaultdict, deque
from urllib.parse import urlparse

MAX_EMAIL_LENGTH = 254
MAX_PASSWORD_LENGTH = 72          # Supabase (bcrypt) ignores anything past 72 bytes
MIN_PASSWORD_LENGTH = 8

# The most common leaked passwords. Anything on this list is refused.
COMMON_PASSWORDS = {
    "password", "password1", "password12", "password123", "password1234", "passw0rd", "p@ssword",
    "p@ssw0rd", "12345678", "123456789", "1234567890", "12345678910", "11111111", "00000000",
    "87654321", "88888888", "qwertyui", "qwerty12", "qwerty123", "qwertyuiop", "1q2w3e4r",
    "1qaz2wsx", "zaq12wsx", "asdfghjk", "asdfasdf", "zxcvbnm1", "iloveyou", "iloveyou1",
    "sunshine", "princess", "football", "baseball", "basketball", "superman", "batman123",
    "trustno1", "letmein1", "welcome1", "welcome123", "abc12345", "abcd1234", "admin123",
    "administrator", "changeme", "default1", "monkey123", "dragon123", "master123", "shadow123",
    "michael1", "jennifer", "computer", "internet", "whatever", "starwars", "pokemon1",
    "minecraft", "fortnite", "roblox123", "liverpool", "chelsea1", "arsenal1", "charlie1",
    "freedom1", "hello123", "hellohello", "loveyou1", "secret123", "summer2024", "summer2025",
    "summer2026", "winter2025", "winter2026", "spring2026", "autumn2026", "2026password",
    "stocks123", "money123", "investing", "trading1", "bitcoin1", "aaaaaaaa", "abcdefgh",
    "qwertyuiop1", "11223344", "12341234", "123123123", "123321123", "987654321", "123qweasd",
}


# ---------- Rate limiting ----------

class RateLimiter:
    """Counts attempts per key (an email or an IP address) over a time window.

    Kept in server memory, shared by every visitor of the running app.
    """

    def __init__(self):
        self._events: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def _prune(self, key: str, window: float, now: float) -> deque:
        events = self._events[key]
        while events and events[0] <= now - window:
            events.popleft()
        return events

    def retry_after(self, key: str, limit: int, window: float) -> int:
        """Seconds until another attempt is allowed (0 = allowed now)."""
        now = time.monotonic()
        with self._lock:
            events = self._prune(key, window, now)
            if len(events) < limit:
                return 0
            return max(1, int(events[0] + window - now) + 1)

    def hit(self, key: str) -> None:
        with self._lock:
            self._events[key].append(time.monotonic())
            if len(self._events) > 50_000:   # stop memory growing forever
                self._events.clear()

    def reset(self, key: str) -> None:
        with self._lock:
            self._events.pop(key, None)


# (limit, window in seconds) for each protected action
LIMITS = {
    "login_email": (5, 15 * 60),        # wrong passwords for one account
    "login_ip": (20, 15 * 60),          # login attempts from one connection
    "signup_ip": (5, 60 * 60),
    "verify_email": (5, 15 * 60),       # wrong verification codes
    "resend_email": (3, 60 * 60),
    "reset_request_email": (3, 60 * 60),
    "reset_request_ip": (10, 60 * 60),
    "reset_code_email": (5, 15 * 60),
    "account_change": (20, 60 * 60),    # username / webhook changes per account
}


def wait_message(seconds: int) -> str:
    if seconds < 60:
        return f"Please wait {seconds} seconds and try again."
    minutes = max(1, round(seconds / 60))
    return f"Too many attempts. Please wait about {minutes} minute{'s' if minutes != 1 else ''} and try again."


# ---------- Passwords ----------

def password_problem(password: str, email: str = "", username: str = "") -> str | None:
    """Return a message if the password is too weak, otherwise None."""
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"Passwords need at least {MIN_PASSWORD_LENGTH} characters."
    if len(password.encode("utf-8")) > MAX_PASSWORD_LENGTH:
        return f"Passwords can be at most {MAX_PASSWORD_LENGTH} characters."
    lowered = password.lower()
    if lowered in COMMON_PASSWORDS or lowered.rstrip("!.?1") in COMMON_PASSWORDS:
        return "That password is too common and easy to guess. Please choose another."
    if len(set(password)) <= 2:
        return "That password is too easy to guess. Please choose another."
    local_part = email.split("@")[0].lower() if email else ""
    for personal in (local_part, (username or "").lower()):
        if len(personal) >= 4 and personal in lowered:
            return "Your password shouldn't contain your username or email."
    return None


# ---------- Safe text and links ----------

_MARKDOWN_SPECIAL = re.compile(r"([\\`*_{}\[\]()#+\-.!|<>~$])")


def safe_markdown(text: str) -> str:
    """Escape text so it shows exactly as written (no formatting, links or HTML)."""
    return _MARKDOWN_SPECIAL.sub(r"\\\1", html.escape(str(text), quote=False))


def safe_html(text: str) -> str:
    """Escape text for use inside HTML."""
    return html.escape(str(text), quote=True)


def safe_url(url: str) -> str | None:
    """Only allow normal web links (blocks javascript: and other tricks)."""
    try:
        parsed = urlparse(str(url).strip())
    except ValueError:
        return None
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None
    if any(ch in str(url) for ch in "\"'<> \n\r\t"):
        return None
    return str(url).strip()


# ---------- Security log ----------

def mask_email(email: str) -> str:
    """a***@gmail.com, so logs don't contain full email addresses."""
    email = str(email or "")
    if "@" not in email:
        return "***"
    name, domain = email.split("@", 1)
    return f"{name[:1]}***@{domain}"


def log_event(event: str, **fields) -> None:
    """Write a security event to the server log (visible in Streamlit Cloud's logs).

    Never pass passwords, codes, or keys here.
    """
    safe = {k: (mask_email(v) if k == "email" else v) for k, v in fields.items()}
    print("SECURITY " + json.dumps({"event": event, "time": int(time.time()), **safe}, default=str), flush=True)
