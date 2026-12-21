"""Data fetching: prices, live quotes, news, earnings dates, and economic data.

This file has no Streamlit code, so the website (app.py), the alert script
(alerts.py) and the data-collection script (build_dataset.py) can all use it.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import yfinance as yf

MARKET_TZ = "America/New_York"
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
EARNINGS_COLUMNS = ["timestamp", "eps_estimate", "eps_actual", "surprise_pct"]


# ---------- Helpers ----------

def yahoo_symbol(symbol: str) -> str:
    """Yahoo writes class shares with a dash: BRK.B -> BRK-B."""
    return str(symbol).upper().strip().replace(".", "-")


def now_market_time() -> pd.Timestamp:
    """Current New York time, without timezone info."""
    return pd.Timestamp.now(tz=MARKET_TZ).tz_localize(None)


# New York Stock Exchange full-day holidays. Add next year's dates each December
# (listed at nyse.com/markets/hours-calendars). Early 1 PM closes are not included.
MARKET_HOLIDAYS = {
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19",
    "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25",
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18",
    "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24",
}


def is_market_open(now: pd.Timestamp | None = None) -> bool:
    """True during regular trading hours (9:30 AM to 4:00 PM New York, Mon-Fri, not holidays)."""
    now = now if now is not None else now_market_time()
    if now.weekday() >= 5 or now.strftime("%Y-%m-%d") in MARKET_HOLIDAYS:
        return False
    minutes = now.hour * 60 + now.minute
    return 9 * 60 + 30 <= minutes < 16 * 60


def _to_market_naive(value) -> pd.Timestamp:
    """Convert any date/time to New York time without timezone info."""
    ts = pd.Timestamp(value)
    if ts.tzinfo is not None:
        ts = ts.tz_convert(MARKET_TZ).tz_localize(None)
    return ts


def _clean_history(df: pd.DataFrame, daily: bool) -> pd.DataFrame:
    if df is None or df.empty or "Close" not in df.columns:
        return pd.DataFrame()
    df = df.copy()
    index = pd.DatetimeIndex([_to_market_naive(i) for i in df.index])
    df.index = index.normalize() if daily else index
    df = df[~df.index.duplicated(keep="last")].sort_index()
    return df[df["Close"].notna() & (df["Close"] > 0)]


# ---------- Prices ----------

def get_prices(ticker: str, period: str = "10y") -> pd.DataFrame:
    """Daily prices adjusted for splits and dividends. One row per trading day.

    Returns an empty DataFrame if anything goes wrong.
    """
    try:
        df = yf.Ticker(yahoo_symbol(ticker)).history(period=period, interval="1d", auto_adjust=True)
    except Exception:
        return pd.DataFrame()
    return _clean_history(df, daily=True)


def get_intraday(ticker: str, period: str, interval: str) -> pd.DataFrame:
    """Intraday prices (for the 1D, 1W and 1M chart views), New York time."""
    try:
        df = yf.Ticker(yahoo_symbol(ticker)).history(
            period=period, interval=interval, auto_adjust=True, prepost=False
        )
    except Exception:
        return pd.DataFrame()
    return _clean_history(df, daily=False)


def get_live_quote(ticker: str) -> dict | None:
    """Latest price and change vs. the previous close."""
    symbol = yahoo_symbol(ticker)
    price = previous_close = None
    try:
        info = yf.Ticker(symbol).fast_info
        price = info["lastPrice"]
        previous_close = info["previousClose"]
    except Exception:
        pass

    if price is None or not np.isfinite(price) or price <= 0:
        recent = get_intraday(ticker, "1d", "1m")
        if recent.empty:
            return None
        price = float(recent["Close"].iloc[-1])

    if previous_close is None or not np.isfinite(previous_close) or previous_close <= 0:
        daily = get_prices(ticker, "5d")
        if len(daily) >= 2:
            today = now_market_time().normalize()
            earlier = daily[daily.index < today]
            previous_close = float(earlier["Close"].iloc[-1]) if not earlier.empty else float(daily["Close"].iloc[-2])
        else:
            previous_close = price

    change = float(price) - float(previous_close)
    return {
        "price": float(price),
        "previous_close": float(previous_close),
        "change": change,
        "change_pct": change / float(previous_close) * 100 if previous_close else 0.0,
        "as_of": now_market_time(),
    }


# ---------- News ----------

def _nested(data, *keys):
    for key in keys:
        if not isinstance(data, dict):
            return None
        data = data.get(key)
    return data


def get_news(ticker: str, count: int = 20) -> list[dict]:
    """Recent headlines, newest first. Handles both of Yahoo's news formats."""
    try:
        stock = yf.Ticker(yahoo_symbol(ticker))
        raw = stock.get_news(count=count) if hasattr(stock, "get_news") else stock.news
    except Exception:
        return []
    if not isinstance(raw, list):
        return []

    articles = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        content = item.get("content") if isinstance(item.get("content"), dict) else item
        title = content.get("title")
        link = (
            _nested(content, "clickThroughUrl", "url")
            or _nested(content, "canonicalUrl", "url")
            or content.get("link")
        )
        publisher = _nested(content, "provider", "displayName") or content.get("publisher") or ""
        published = None
        try:
            if content.get("pubDate"):
                published = _to_market_naive(content["pubDate"])
            elif content.get("providerPublishTime"):
                published = _to_market_naive(pd.Timestamp(int(content["providerPublishTime"]), unit="s", tz="UTC"))
        except Exception:
            published = None
        if title and link:
            articles.append(
                {
                    "title": str(title),
                    "link": str(link),
                    "publisher": str(publisher),
                    "published": published,
                    "summary": str(content.get("summary") or ""),
                }
            )

    articles.sort(key=lambda a: a["published"] or pd.Timestamp.min, reverse=True)
    return articles


# ---------- Earnings ----------

def _numeric_column(raw: pd.DataFrame, name: str) -> np.ndarray:
    if name in raw.columns:
        return pd.to_numeric(raw[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(raw), np.nan)


def get_earnings_dates(ticker: str, limit: int = 60) -> pd.DataFrame:
    """Past and upcoming earnings reports, oldest first (60 = about 15 years).

    Columns: timestamp (New York time), eps_estimate, eps_actual, surprise_pct.
    """
    try:
        raw = yf.Ticker(yahoo_symbol(ticker)).get_earnings_dates(limit=min(int(limit), 100))
    except Exception:
        raw = None
    if raw is None or raw.empty:
        return pd.DataFrame(columns=EARNINGS_COLUMNS)

    try:
        timestamps = [_to_market_naive(i) for i in raw.index]
    except Exception:
        return pd.DataFrame(columns=EARNINGS_COLUMNS)

    out = pd.DataFrame(
        {
            "timestamp": timestamps,
            "eps_estimate": _numeric_column(raw, "EPS Estimate"),
            "eps_actual": _numeric_column(raw, "Reported EPS"),
            "surprise_pct": _numeric_column(raw, "Surprise(%)"),
        }
    )
    out = out.dropna(subset=["timestamp"]).sort_values("timestamp")
    out = out.loc[~out["timestamp"].dt.normalize().duplicated(keep="last")]
    return out.reset_index(drop=True)


def get_next_earnings(ticker: str, earnings: pd.DataFrame | None = None) -> pd.Timestamp | None:
    """Date and time of the next earnings report, or None if unknown."""
    today = now_market_time().normalize()

    if earnings is None:
        earnings = get_earnings_dates(ticker)
    if not earnings.empty:
        upcoming = earnings[(earnings["timestamp"] >= today) & earnings["eps_actual"].isna()]
        if not upcoming.empty:
            return upcoming["timestamp"].iloc[0]

    try:
        calendar = yf.Ticker(yahoo_symbol(ticker)).calendar
    except Exception:
        return None

    dates = None
    if isinstance(calendar, dict):
        dates = calendar.get("Earnings Date")
    elif isinstance(calendar, pd.DataFrame) and "Earnings Date" in calendar.index:
        dates = list(calendar.loc["Earnings Date"].values)
    if dates is None:
        return None
    if not isinstance(dates, (list, tuple)):
        dates = [dates]

    candidates = []
    for d in dates:
        try:
            if d is None or pd.isna(d):
                continue
            ts = _to_market_naive(d)
        except Exception:
            continue
        if ts >= today:
            candidates.append(ts)
    return min(candidates) if candidates else None


# ---------- Economic data ----------

def get_fred_series(series_id: str) -> pd.Series:
    """Download an economic data series from FRED (free, no key needed)."""
    try:
        df = pd.read_csv(FRED_URL.format(series=series_id))
    except Exception:
        return pd.Series(dtype=float)
    if df.empty or df.shape[1] < 2:
        return pd.Series(dtype=float)

    dates = pd.to_datetime(df.iloc[:, 0], errors="coerce")
    values = pd.to_numeric(df.iloc[:, 1], errors="coerce")
    series = pd.Series(values.to_numpy(dtype=float), index=pd.DatetimeIndex(dates), name=series_id)
    series = series[series.index.notna()].dropna()
    return series.sort_index()
