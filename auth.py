"""Log in, sign up, email verification, password reset, and usernames.

Two ways to sign in:
- Google, using Streamlit's built-in login (st.login).
- Email + password, using Supabase Auth. Supabase stores the passwords
  (securely hashed) and sends the verification and password-reset emails.

Both end up with a verified email address. The profile (username + watchlists)
is linked to that email, so a person who uses both methods with the same Gmail
address has one account.
"""

from __future__ import annotations

import ipaddress
import re
import time

import streamlit as st

from db import AccountError, AccountStore
from security import (
    LIMITS, MAX_EMAIL_LENGTH, MIN_PASSWORD_LENGTH, RateLimiter, log_event, password_problem,
    safe_markdown, wait_message,
)

EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
MIN_PASSWORD = MIN_PASSWORD_LENGTH
IDLE_TIMEOUT = 2 * 60 * 60          # email logins expire after 2 hours without activity
MAX_SESSION_AGE = 24 * 60 * 60      # ...and after 24 hours no matter what
GOOGLE_MAX_AGE = 7 * 24 * 60 * 60   # Google logins must be renewed every 7 days

DB_DOWN = "Could not reach the account database. Please try again in a moment."

FRIENDLY_ERRORS = {
    "invalid_credentials": "Wrong email or password.",
    "email_not_confirmed": "Please verify your email first. Check your inbox (and spam folder).",
    "user_already_exists": "An account with this email already exists. Log in instead.",
    "email_exists": "An account with this email already exists. Log in instead.",
    "weak_password": f"Please choose a stronger password (at least {MIN_PASSWORD} characters).",
    "over_email_send_rate_limit": "Too many emails sent. Please wait a few minutes and try again.",
    "over_request_rate_limit": "Too many attempts. Please wait a few minutes and try again.",
    "otp_expired": "That code has expired or is wrong. Request a new one.",
    "email_address_invalid": "Please enter a valid email address.",
    "signup_disabled": "New sign-ups are currently turned off.",
}


# ---------- Configuration ----------

def _secret(*keys):
    try:
        value = st.secrets
        for key in keys:
            value = value[key]
        return value
    except Exception:
        return None


def accounts_enabled() -> bool:
    return bool(_secret("supabase", "url") and _secret("supabase", "anon_key") and _secret("supabase", "service_role_key"))


def google_enabled() -> bool:
    return bool(_secret("auth", "google", "client_id") and _secret("auth", "redirect_uri") and _secret("auth", "cookie_secret"))


@st.cache_resource(show_spinner=False)
def get_store() -> AccountStore:
    return AccountStore.connect(_secret("supabase", "url"), _secret("supabase", "service_role_key"))


@st.cache_resource(show_spinner=False)
def get_limiter() -> RateLimiter:
    return RateLimiter()


def client_ip() -> str | None:
    """The visitor's public IP address, if Streamlit knows it."""
    try:
        ip = st.context.ip_address
        if ip and not ipaddress.ip_address(ip).is_private and not ipaddress.ip_address(ip).is_loopback:
            return ip
    except Exception:
        pass
    return None


def blocked(action: str, key: str | None) -> str | None:
    """A 'please wait' message if this action has been tried too often, otherwise None."""
    if not key:
        return None
    limit, window = LIMITS[action]
    seconds = get_limiter().retry_after(f"{action}:{key}", limit, window)
    if seconds:
        log_event("rate_limited", action=action)
        return wait_message(seconds)
    return None


def record(action: str, key: str | None) -> None:
    if key:
        get_limiter().hit(f"{action}:{key}")


def _session_key() -> str:
    """A random id for this browser session (used when the IP address is unknown)."""
    if "security_session_id" not in st.session_state:
        import secrets
        st.session_state["security_session_id"] = secrets.token_hex(16)
    return st.session_state["security_session_id"]


def _requester() -> str:
    return client_ip() or f"session:{_session_key()}"


def _auth_client():
    """A Supabase client for this browser session only (holds the login session)."""
    if "supabase_auth_client" not in st.session_state:
        from supabase import create_client
        st.session_state["supabase_auth_client"] = create_client(
            _secret("supabase", "url"), _secret("supabase", "anon_key")
        )
    return st.session_state["supabase_auth_client"]


def _friendly(error: Exception) -> str:
    code = getattr(error, "code", None)
    if code in FRIENDLY_ERRORS:
        return FRIENDLY_ERRORS[code]
    message = str(getattr(error, "message", "") or error)
    lowered = message.lower()
    if "invalid login" in lowered:
        return FRIENDLY_ERRORS["invalid_credentials"]
    if "not confirmed" in lowered:
        return FRIENDLY_ERRORS["email_not_confirmed"]
    if "expired" in lowered or ("invalid" in lowered and "token" in lowered):
        return FRIENDLY_ERRORS["otp_expired"]
    if "rate limit" in lowered:
        return FRIENDLY_ERRORS["over_request_rate_limit"]
    return "Something went wrong. Please try again."


# ---------- Who is logged in ----------

def google_user() -> dict | None:
    try:
        user = st.user
        if not user.get("is_logged_in", False):
            return None
        email = user.get("email")
        if not email or user.get("email_verified") is False:
            return None
        issued_at = user.get("iat")
        return {
            "email": str(email).strip().lower(), "provider": "google", "name": user.get("name") or "",
            "issued_at": float(issued_at) if isinstance(issued_at, (int, float)) else None,
        }
    except Exception:
        return None


def _expire(reason: str) -> None:
    for key in ["email_user", "profile", "active_watchlist_id", "lists_cache"]:
        st.session_state.pop(key, None)
    st.session_state["flash"] = reason


def current_identity() -> dict | None:
    """The logged-in person's verified email and login method, or None.

    Email logins time out after 2 hours idle or 24 hours total.
    """
    email_user = st.session_state.get("email_user")
    if email_user:
        now = time.time()
        if now - email_user.get("last_seen", now) > IDLE_TIMEOUT or now - email_user.get("login_time", now) > MAX_SESSION_AGE:
            _expire("You were logged out for security. Please log in again.")
            return None
        email_user["last_seen"] = now
        return email_user
    user = google_user()
    if user and user.get("issued_at") and time.time() - user["issued_at"] > GOOGLE_MAX_AGE:
        try:
            st.logout()
        except Exception:
            pass
        return None
    return user


def current_profile() -> dict | None:
    """The logged-in person's profile (with username), or None."""
    if not accounts_enabled():
        return None
    identity = current_identity()
    if not identity:
        return None
    st.session_state.pop("profile_lookup_failed", None)
    cached = st.session_state.get("profile")
    if cached and cached.get("email") == identity["email"]:
        return cached
    try:
        profile = get_store().get_profile_by_email(identity["email"])
    except Exception:
        st.session_state["profile_lookup_failed"] = True
        st.error("Could not reach the account database. Please try again in a moment.")
        return None
    if profile:
        st.session_state["profile"] = profile
    return profile


def refresh_profile() -> None:
    st.session_state.pop("profile", None)


def log_out() -> None:
    identity = current_identity()
    for key in ["email_user", "profile", "active_watchlist_id", "lists_cache", "pending_email",
                "pending_username", "reset_email"]:
        st.session_state.pop(key, None)
    if identity and identity["provider"] == "email":
        try:
            _auth_client().auth.sign_out()
        except Exception:
            pass
        st.session_state.pop("supabase_auth_client", None)
        st.rerun()
    elif identity and identity["provider"] == "google":
        st.logout()


# ---------- Screens ----------

def _valid_email(email: str) -> bool:
    return bool(EMAIL_PATTERN.match(email or ""))


def _start_email_session(email: str) -> None:
    now = time.time()
    st.session_state["email_user"] = {
        "email": email, "provider": "email", "name": "", "login_time": now, "last_seen": now,
    }
    refresh_profile()


def _go_to_verify(email: str) -> None:
    """Switch to the verification screen with a note explaining why."""
    st.session_state["pending_email"] = email
    st.session_state["verify_notice"] = "Your email isn't verified yet. Use the code or link we sent you."
    st.rerun()


def _login_form() -> None:
    with st.form("login_form"):
        email = st.text_input("Email", max_chars=MAX_EMAIL_LENGTH).strip().lower()
        password = st.text_input("Password", type="password", max_chars=128)
        submitted = st.form_submit_button("Log in", type="primary")
    if not submitted:
        return
    if not _valid_email(email) or not password:
        st.error("Enter your email and password.")
        return
    wait = blocked("login_email", email) or blocked("login_ip", _requester())
    if wait:
        st.error(wait)
        return
    record("login_ip", _requester())
    try:
        response = _auth_client().auth.sign_in_with_password({"email": email, "password": password})
    except Exception as error:
        message = _friendly(error)
        if message == FRIENDLY_ERRORS["email_not_confirmed"]:
            _go_to_verify(email)
        record("login_email", email)
        log_event("login_failed", email=email, ip=client_ip())
        st.error(message)
        return
    user = getattr(response, "user", None)
    if not user or not getattr(user, "email_confirmed_at", None):
        _go_to_verify(email)
    metadata = getattr(user, "user_metadata", None) or {}
    if metadata.get("username") and not st.session_state.get("pending_username"):
        st.session_state["pending_username"] = str(metadata["username"])
    get_limiter().reset(f"login_email:{email}")
    log_event("login_ok", email=email)
    _start_email_session(str(user.email).lower())
    st.rerun()


def _signup_form() -> None:
    with st.form("signup_form"):
        username = st.text_input("Username", max_chars=20,
                                 help="3-20 characters: letters, numbers and underscores.").strip()
        email = st.text_input("Email", max_chars=MAX_EMAIL_LENGTH).strip().lower()
        password = st.text_input("Password", type="password", max_chars=128,
                                 help=f"At least {MIN_PASSWORD} characters. Avoid common passwords.")
        confirm = st.text_input("Confirm password", type="password", max_chars=128)
        submitted = st.form_submit_button("Create account", type="primary")
    if not submitted:
        return
    wait = blocked("signup_ip", _requester())
    if wait:
        st.error(wait)
        return

    try:
        store = get_store()
        from db import validate_username
        username = validate_username(username)
        if not store.username_available(username):
            raise AccountError("That username is taken. Please choose another.")
    except AccountError as error:
        st.error(str(error))
        return
    except Exception:
        st.error(DB_DOWN)
        return
    if not _valid_email(email):
        st.error("Please enter a valid email address.")
        return
    problem = password_problem(password, email, username)
    if problem:
        st.error(problem)
        return
    if password != confirm:
        st.error("The passwords don't match.")
        return
    try:
        existing = store.get_profile_by_email(email)
    except Exception:
        st.error(DB_DOWN)
        return
    if existing:
        st.error(FRIENDLY_ERRORS["user_already_exists"])
        return

    record("signup_ip", _requester())
    log_event("signup", email=email, ip=client_ip())
    try:
        response = _auth_client().auth.sign_up(
            {"email": email, "password": password, "options": {"data": {"username": username}}}
        )
    except Exception as error:
        st.error(_friendly(error))
        return

    user = getattr(response, "user", None)
    # Supabase returns a user with no identities when the email is already registered.
    if user is not None and getattr(user, "identities", None) == []:
        st.error(FRIENDLY_ERRORS["user_already_exists"])
        return
    st.session_state["pending_email"] = email
    st.session_state["pending_username"] = username
    st.rerun()


def _verify_screen() -> None:
    email = st.session_state["pending_email"]
    st.subheader("Verify your email")
    if st.session_state.get("verify_notice"):
        st.warning(st.session_state.pop("verify_notice"))
    st.write(f"We sent a verification email to **{safe_markdown(email)}**. "
             "Click the link in it, or enter the 6-digit code below.")
    st.caption("Can't find it? Check your spam or promotions folder.")

    with st.form("verify_form"):
        code = st.text_input("Verification code", max_chars=10).strip()
        submitted = st.form_submit_button("Verify", type="primary")
    wait = blocked("verify_email", email) if submitted else None
    if wait:
        st.error(wait)
    elif submitted:
        if not code.isdigit():
            st.error("Enter the numbers from the email.")
        else:
            verified = False
            last_error: Exception = ValueError("invalid token")
            for kind in ("email", "signup"):
                try:
                    response = _auth_client().auth.verify_otp({"email": email, "token": code, "type": kind})
                    verified = bool(getattr(response, "user", None))
                    if verified:
                        break
                except Exception as error:
                    last_error = error
            if verified:
                metadata = getattr(response.user, "user_metadata", None) or {}
                if metadata.get("username") and not st.session_state.get("pending_username"):
                    st.session_state["pending_username"] = str(metadata["username"])
                get_limiter().reset(f"verify_email:{email}")
                log_event("email_verified", email=email)
                _start_email_session(email)
                st.session_state.pop("pending_email", None)
                st.rerun()
            else:
                record("verify_email", email)
                log_event("verify_failed", email=email, ip=client_ip())
                st.error(_friendly(last_error))

    c1, c2 = st.columns(2)
    if c1.button("I clicked the link, log me in"):
        st.session_state.pop("pending_email", None)
        st.session_state["flash"] = "Great. Log in with your email and password."
        st.rerun()
    if c2.button("Resend email"):
        wait = blocked("resend_email", email)
        if wait:
            st.error(wait)
            return
        record("resend_email", email)
        try:
            _auth_client().auth.resend({"type": "signup", "email": email})
            st.success("Sent. It can take a minute to arrive.")
        except Exception as error:
            st.error(_friendly(error))
    if st.button("Use a different email"):
        st.session_state.pop("pending_email", None)
        st.rerun()


def _reset_screen() -> None:
    reset_email = st.session_state.get("reset_email")
    if not reset_email:
        with st.form("reset_request_form"):
            email = st.text_input("Your account email", max_chars=MAX_EMAIL_LENGTH).strip().lower()
            submitted = st.form_submit_button("Send reset code")
        if submitted:
            if not _valid_email(email):
                st.error("Please enter a valid email address.")
                return
            wait = blocked("reset_request_email", email) or blocked("reset_request_ip", _requester())
            if wait:
                st.error(wait)
                return
            record("reset_request_email", email)
            record("reset_request_ip", _requester())
            log_event("reset_requested", email=email, ip=client_ip())
            try:
                _auth_client().auth.reset_password_for_email(email)
            except Exception as error:
                st.error(_friendly(error))
                return
            st.session_state["reset_email"] = email
            st.rerun()
        return

    st.write(f"If **{safe_markdown(reset_email)}** has an account, we sent it a 6-digit reset code.")
    with st.form("reset_form"):
        code = st.text_input("Reset code", max_chars=10).strip()
        new_password = st.text_input("New password", type="password", max_chars=128)
        confirm = st.text_input("Confirm new password", type="password", max_chars=128)
        submitted = st.form_submit_button("Change password", type="primary")
    if submitted:
        problem = password_problem(new_password, reset_email)
        wait = blocked("reset_code_email", reset_email)
        if wait:
            st.error(wait)
        elif problem:
            st.error(problem)
        elif new_password != confirm:
            st.error("The passwords don't match.")
        elif not code.isdigit():
            st.error("Enter the numbers from the email.")
        else:
            try:
                client = _auth_client()
                client.auth.verify_otp({"email": reset_email, "token": code, "type": "recovery"})
            except Exception as error:
                record("reset_code_email", reset_email)
                log_event("reset_code_failed", email=reset_email, ip=client_ip())
                st.error(_friendly(error))
                return
            try:
                client.auth.update_user({"password": new_password})
                client.auth.sign_out()
            except Exception as error:
                st.error(_friendly(error))
                return
            get_limiter().reset(f"reset_code_email:{reset_email}")
            get_limiter().reset(f"login_email:{reset_email}")
            log_event("password_reset", email=reset_email)
            st.session_state.pop("reset_email", None)
            st.success("Password changed. You can log in now.")
    if st.button("Start over"):
        st.session_state.pop("reset_email", None)
        st.rerun()


def login_screen() -> None:
    """Shown on the Account page when nobody is logged in."""
    st.header("Account")
    if not accounts_enabled():
        st.info("Accounts aren't set up yet. See SETUP_ACCOUNTS.md in the project to turn them on.")
        return

    if st.session_state.get("pending_email"):
        _verify_screen()
        return
    if st.session_state.get("flash"):
        st.success(st.session_state.pop("flash"))

    if google_enabled():
        if st.button("Continue with Google", type="primary"):
            st.login("google")
        st.caption("or use your email")

    log_in_tab, sign_up_tab, reset_tab = st.tabs(["Log in", "Create account", "Forgot password"])
    with log_in_tab:
        _login_form()
    with sign_up_tab:
        _signup_form()
    with reset_tab:
        _reset_screen()


def choose_username_screen(identity: dict) -> None:
    """First login (usually with Google): pick a username to create the profile."""
    st.header("Choose your username")
    st.write(f"Signed in as **{safe_markdown(identity['email'])}**. Pick a username to finish setting up your account.")
    suggested = st.session_state.get("pending_username", "")[:20]
    with st.form("username_form"):
        username = st.text_input("Username", value=suggested, max_chars=20,
                                 help="3-20 characters: letters, numbers and underscores.")
        submitted = st.form_submit_button("Continue", type="primary")
    if submitted:
        try:
            profile = get_store().create_profile(identity["email"], username)
        except AccountError as error:
            st.error(str(error))
            return
        except Exception:
            st.error("Could not reach the account database. Please try again in a moment.")
            return
        st.session_state["profile"] = profile
        st.session_state.pop("pending_username", None)
        st.rerun()
    if st.button("Log out"):
        log_out()


def account_settings(profile: dict) -> None:
    """Shown on the Account page when logged in."""
    identity = current_identity() or {}
    st.header("Account")
    st.write(f"**{safe_markdown(profile['username'])}** · {safe_markdown(profile['email'])} · "
             f"signed in with {'Google' if identity.get('provider') == 'google' else 'email'}")

    with st.form("username_change_form"):
        new_username = st.text_input("Username", value=profile["username"], max_chars=20)
        if st.form_submit_button("Save username"):
            wait = blocked("account_change", profile["id"])
            if wait:
                st.error(wait)
                return
            record("account_change", profile["id"])
            try:
                st.session_state["profile"] = get_store().change_username(profile["id"], new_username) or profile
                st.success("Username saved.")
            except AccountError as error:
                st.error(str(error))
            except Exception:
                st.error(DB_DOWN)

    st.subheader("Discord alerts")
    st.write("Paste a Discord webhook URL to get earnings alerts for all of your watchlists.")
    st.caption("In Discord: channel settings → Integrations → Webhooks → New Webhook → Copy Webhook URL.")
    with st.form("webhook_form"):
        webhook = st.text_input("Discord webhook URL", value=profile.get("discord_webhook") or "",
                                type="password", max_chars=300)
        if st.form_submit_button("Save"):
            wait = blocked("account_change", profile["id"])
            if wait:
                st.error(wait)
                return
            record("account_change", profile["id"])
            try:
                get_store().set_discord_webhook(profile["id"], webhook)
                refresh_profile()
                st.success("Saved." if webhook.strip() else "Discord alerts turned off.")
            except AccountError as error:
                st.error(str(error))
            except Exception:
                st.error(DB_DOWN)

    st.divider()
    if st.button("Log out"):
        log_out()
