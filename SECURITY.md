# Security

## What the code does

| Threat | Protection |
|---|---|
| Password guessing | 5 wrong passwords → that account is locked for 15 minutes (from any browser). 20 login tries per connection per 15 minutes. |
| Guessing the 6-digit email codes | 5 wrong codes → locked for 15 minutes. Same for password-reset codes. |
| Fake sign-up floods / email spam | 5 sign-ups per connection per hour. Resend and reset emails: 3 per hour per address. |
| Weak passwords | At least 8 characters, no common passwords (password123, qwerty...), can't contain your username or email. |
| Stolen or forgotten logins | Email logins expire after 2 hours idle or 24 hours total. Google logins must be renewed every 7 days. |
| Password theft from the database | Passwords are stored by Supabase (hashed). This app never sees or saves them. |
| Database break-ins | Tables are locked against the public key (row level security + revoked permissions). Only the server's secret key can read them. The database also rejects bad data itself (bad webhooks, names, too many stocks or watchlists). |
| Malicious headlines or names (XSS) | Text from news feeds, Wikipedia and users is escaped before it's shown. Only normal `http(s)` links are allowed (no `javascript:`). |
| Users editing each other's data | Every watchlist change checks it belongs to the logged-in account. |
| Webhook abuse | Only real Discord webhook URLs are accepted, checked again before every send. Redirects are blocked and alerts can never ping @everyone. |
| Strangers editing the shared watchlist | On the public site, guests' changes only last for their visit. |
| Error messages leaking information | Visitors only see a generic message. Details go to the server logs. |
| Forged requests from other sites | Streamlit's XSRF and CORS protection are turned on. |
| Outdated libraries with security holes | Dependabot opens update requests. A weekly GitHub check scans libraries for known holes. |
| Accidentally uploading secret keys | The weekly check fails if a secrets file or key appears in the repo. `.gitignore` blocks the usual secret files. |

Security events (failed logins, lockouts, password resets) are written to the server log with
email addresses masked, e.g. `SECURITY {"event": "login_failed", "email": "s***@gmail.com"}`.
View them in Streamlit Cloud → your app → **Manage app → Logs**.

## Your checklist (things only you can do)

1. **Never share the service_role / secret key or the Google client secret.** They only go in
   Streamlit secrets and GitHub secrets. If one leaks, create a new one right away
   (Supabase → Project Settings → API Keys; Google Cloud → Credentials) and delete the old one.
2. **Turn on two-factor login** for your GitHub, Supabase, Google, and Streamlit accounts.
   Anyone who gets into those can change the code or the database.
3. **Re-run `supabase/schema.sql`** in the Supabase SQL Editor after this update. It's safe to run
   again and adds the new database rules.
4. In Supabase → **Authentication**:
   - **Rate Limits**: keep the defaults or lower them.
   - **Attack Protection**: turn on **Prevent use of leaked passwords** if your plan has it.
   - Keep **Confirm email** turned on.
5. **Review Dependabot pull requests** on GitHub when they appear, and merge the security ones.
6. If the **Security check** workflow fails, open it on GitHub's Actions tab to see why.

## Limits to know about

- The lockout counters live in the app's memory, so they reset when the app restarts.
  Supabase has its own limits on top, which don't reset.
- If Streamlit can't see a visitor's IP address, the per-connection limits apply per
  browser session instead. The per-account limits always apply.
