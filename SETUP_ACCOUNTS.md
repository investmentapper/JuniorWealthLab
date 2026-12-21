# Turning on accounts (about 30-45 minutes, one time)

Until you finish this, the site works in guest mode with one shared watchlist.

> Some of these services may require the account owner to be 18 or older. If so,
> ask a parent to create the account and add you to it.

---

## 1. Supabase (accounts, passwords, watchlists) - free

1. Go to supabase.com → **New project**. Pick a name and a strong database password.
2. Open **SQL Editor** → **New query**, paste everything from `supabase/schema.sql`, and click **Run**.
3. Open **Project Settings → API Keys** and copy:
   - **Project URL** (looks like `https://abcd1234.supabase.co`)
   - the **anon / public** key (or **publishable** key)
   - the **service_role** key (or **secret** key). Keep this one private. Never post it anywhere.
4. **Authentication → Sign In / Providers → Email**: make sure **Confirm email** is ON.
   Set the minimum password length to 8.
5. **Authentication → URL Configuration**: set **Site URL** to your app's address,
   for example `https://your-app.streamlit.app`.

## 2. Sending the verification emails from your Gmail - free

Supabase's built-in email sender only delivers to members of your own Supabase team and is
limited to 2 emails per hour, so real users would never get their verification email.
Connect your Gmail instead:

1. In your Google account (myaccount.google.com) → **Security**, turn on **2-Step Verification**.
2. Search for **App passwords** in your Google account, create one named "Supabase", and copy the
   16-letter password.
3. In Supabase: **Authentication → Emails → SMTP Settings** → turn on **Custom SMTP**:
   - Sender email: your Gmail address
   - Sender name: whatever you want users to see
   - Host: `smtp.gmail.com`
   - Port: `465`
   - Username: your Gmail address
   - Password: the 16-letter app password
4. **Authentication → Rate Limits**: raise the email limit if you expect lots of sign-ups
   (Gmail allows roughly 500 emails per day).

### Add the 6-digit codes to the emails
Users can verify by clicking the link **or** typing a code. The code needs to be in the email:

- **Authentication → Emails → Templates → Confirm signup**, use:
  ```html
  <h2>Confirm your email</h2>
  <p>Your verification code is: <strong>{{ .Token }}</strong></p>
  <p>Or click here: <a href="{{ .ConfirmationURL }}">Confirm my email</a></p>
  ```
- **Reset password** template, use:
  ```html
  <h2>Reset your password</h2>
  <p>Your reset code is: <strong>{{ .Token }}</strong></p>
  <p>Enter it on the Account page under "Forgot password".</p>
  ```

## 3. Google login - free

1. Go to console.cloud.google.com → create a new project.
2. **APIs & Services → OAuth consent screen**: choose **External**, fill in the app name and
   your email, and save. When you're ready for anyone to use it, click **Publish app**
   (while it's in "Testing", only test users you list can log in).
3. **APIs & Services → Credentials → Create credentials → OAuth client ID**:
   - Application type: **Web application**
   - Authorized redirect URIs, add both:
     - `https://your-app.streamlit.app/oauth2callback`
     - `http://localhost:8501/oauth2callback` (for testing on your computer)
4. Copy the **Client ID** and **Client secret**.

## 4. Put the keys into Streamlit

On share.streamlit.io → your app → **Settings → Secrets**, paste the contents of
`secrets.toml.example` and fill in your values. For `cookie_secret`, use any long random
string (mash the keyboard for 40+ characters).

To test on your computer, save the same text as `.streamlit/secrets.toml`. Never upload that
file to GitHub (it's already in `.gitignore`).

## 5. Account alerts on Discord

Each user can paste their own Discord webhook on the **Account** page. For the daily
alert run to see their watchlists, add two secrets in GitHub
(repo → **Settings → Secrets and variables → Actions**):

- `SUPABASE_URL`: your Project URL
- `SUPABASE_SERVICE_ROLE_KEY`: the service_role / secret key

## How it fits together

- Passwords are stored by Supabase (hashed). This app never sees or stores them.
- A Google login and an email login with the same Gmail address share one account.
- Watchlists are linked to the account and are only read or changed by the server, using the
  secret key. The database tables are locked against direct access from browsers.
