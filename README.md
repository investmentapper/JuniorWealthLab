# Junior Wealth Lab

A free learning platform for investing: track stock catalysts and earnings, explore the data, and learn from 60 beginner lessons.

# Setup

## Run on your computer
```
pip install -r requirements.txt
streamlit run app.py
```

## Put it online (free)
Go to share.streamlit.io, sign in with GitHub, pick this repo and `app.py`.

## Train the S&P 500 prediction models
Option A (no computer needed): on GitHub, open **Actions** → **Build dataset and train model** → **Run workflow**.
It collects about 10+ years of earnings for every S&P 500 stock, trains the models, and saves them to this repo
(30-60 minutes). It also re-runs every Sunday.

Option B (your computer):
```
python build_dataset.py      # add --limit 20 for a quick test
python train_model.py
```
Then upload `data/earnings_dataset.csv.gz`, `models/earnings_model.joblib` and `models/metrics.json` to GitHub.

## User accounts (Google login, email sign-up, usernames, saved watchlists)
Follow `SETUP_ACCOUNTS.md`. Until then the site runs in guest mode.

## Security
See `SECURITY.md` for what's protected and a short checklist of things to do.

## Discord alerts
1. Discord: channel settings → Integrations → Webhooks → copy the URL.
2. GitHub: Settings → Secrets and variables → Actions → new secret `DISCORD_WEBHOOK_URL`.
3. GitHub: Actions → **Earnings alerts** → Run workflow to test.

Alerts use the stocks in `watchlist.json`. Logged-in users can also add their own Discord webhook on the Account page.

## Files
| File | What it does |
|---|---|
| `app.py` | The website |
| `data.py` | Downloads prices, live quotes, news, earnings dates, economic data |
| `model.py` | Measures every earnings reaction (beat/miss, 2-day move, abnormal move) |
| `ml.py` | The machine-learning models and their honest test |
| `sp500.py` | The S&P 500 company list (`data/sp500.csv` is the backup copy) |
| `build_dataset.py` / `train_model.py` | Collect data and train the models |
| `alerts.py` | Sends Discord alerts |
| `storage.py` | Saves the guest/local watchlist |
| `auth.py` | Log in, sign up, email verification, password reset, usernames |
| `db.py` | Saves profiles and watchlists in Supabase |
| `supabase/schema.sql` | Creates the database tables and security rules (run in Supabase) |
| `security.py` | Rate limits, password rules, safe text/links, security log |
| `secrets.toml.example` | Template for the keys Streamlit needs |

## Education

The **Education** tab has 60 beginner lessons in 10 units (money basics → stocks → reading a company →
earnings → catalysts → the economy → market behavior → funds → options basics → psychology & safety).
Each lesson has pages with diagrams, a hands-on activity and a quiz drawn from a large question bank.
Finishing all 60 unlocks a 40-question final exam (85% to pass).

- Lessons: `edu_unit01.py` … `edu_unit10.py`, exam questions: `edu_exam.py`
- Page and quiz logic: `education.py`, building blocks: `lesson_types.py`
- Logged-in users' history is saved in the `lesson_attempts` table (see `supabase/schema.sql`).
