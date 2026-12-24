"""The website.

Run it with:  streamlit run app.py
"""

from __future__ import annotations

import json
import os
import re
from urllib.parse import quote

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

from data import (
    get_earnings_dates, get_fred_series, get_intraday, get_live_quote, get_news,
    get_next_earnings, get_prices, is_market_open, now_market_time,
)
from ml import METRICS_PATH, load_bundle, predict
from model import (
    backtest, compute_earnings_moves, current_volatility, earnings_summary,
    expected_move, timing_label, upcoming_features,
)
from auth import (
    account_settings, accounts_enabled, blocked, choose_username_screen, current_identity, current_profile,
    get_store, login_screen, record,
)
from education import current_lesson_path, page_education
from security import safe_html, safe_markdown, safe_url
from db import AccountError
from sp500 import load_sp500
from urllib.parse import urlparse

from storage import (
    ALERT_DAY_OPTIONS, MAX_TICKERS, clean_alert_days, clean_tickers, load_settings, save_settings,
)

st.set_page_config(page_title="Junior Wealth Lab", page_icon="🐂", layout="wide")

DISCLAIMER = "Historical data and statistics only. Not investment advice."
# Theme colors (teal, coral, mint, grey)
TEAL = "#316879"
CORAL = "#F47A60"
MINT = "#7FE7DC"
GREY = "#CED7D8"
LINE_COLOR = TEAL
UP_COLOR = TEAL
DOWN_COLOR = CORAL

try:  # visitors see a generic message if something crashes; details go to the server logs
    st.set_option("client.showErrorDetails", "none")
except Exception:
    pass

APP_CSS = """
<style>
/* Page background: soft teal glow at the top */
.stApp { background: linear-gradient(180deg, #E3F6F3 0px, #F3FAF9 320px, #F3FAF9 100%); }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.6rem; max-width: 1280px; }

/* Headings */
h1 { color: #1F3D46; letter-spacing: -0.3px; }
h2, h3 { color: #1F3D46; }
h3 { display: inline-block; padding-bottom: 4px; border-bottom: 3px solid transparent;
     border-image: linear-gradient(90deg, #F47A60, #7FE7DC) 1; }

/* Top menu bar: white bar with a teal -> mint -> coral border */
.st-key-topbar {
  background: linear-gradient(#FFFFFF, #FFFFFF) padding-box,
              linear-gradient(90deg, #316879, #7FE7DC 50%, #F47A60) border-box;
  border: 3px solid transparent; border-radius: 18px; padding: 10px 16px;
  box-shadow: 0 6px 22px rgba(49, 104, 121, 0.14); margin-bottom: 10px;
}

/* Pill-style buttons for the menu and the chart ranges */
.st-key-nav [role="radiogroup"], .st-key-chart_view [role="radiogroup"] { gap: 8px; flex-wrap: wrap; }
.st-key-nav [data-testid="stRadioOption"], .st-key-chart_view [data-testid="stRadioOption"],
.st-key-nav label[data-baseweb="radio"], .st-key-chart_view label[data-baseweb="radio"] {
  margin: 0; padding: 6px 16px; border-radius: 999px; border: 2px solid #CED7D8; background: #FFFFFF;
  cursor: pointer; transition: all .15s ease;
}
/* Bigger top menu buttons */
.st-key-nav [role="radiogroup"] { gap: 8px; justify-content: center; }
.st-key-nav [data-testid="stRadioOption"], .st-key-nav label[data-baseweb="radio"] { padding: 9px 15px; }
.st-key-nav p { font-size: 1.06rem !important; font-weight: 600; }
.st-key-topbar_status { text-align: right; margin-top: -6px; }
.st-key-topbar_status p { margin: 0; }
@media (max-width: 640px) {
  .st-key-nav [role="radiogroup"] { gap: 6px; }
  .st-key-nav [data-testid="stRadioOption"], .st-key-nav label[data-baseweb="radio"] { padding: 7px 13px; }
  .st-key-nav p { font-size: 0.98rem !important; }
}
/* hide the little radio circles */
.st-key-nav [data-testid="stRadioOption"] > div > div:first-child,
.st-key-chart_view [data-testid="stRadioOption"] > div > div:first-child,
.st-key-nav label[data-baseweb="radio"] > div:first-child,
.st-key-chart_view label[data-baseweb="radio"] > div:first-child { display: none; }
.st-key-nav [data-testid="stRadioOption"]:hover, .st-key-chart_view [data-testid="stRadioOption"]:hover {
  border-color: #7FE7DC; background: rgba(127, 231, 220, 0.15);
}
.st-key-nav [data-testid="stRadioOption"][data-selected="true"],
.st-key-chart_view [data-testid="stRadioOption"][data-selected="true"],
.st-key-nav label[data-baseweb="radio"]:has(input:checked),
.st-key-chart_view label[data-baseweb="radio"]:has(input:checked) {
  background: linear-gradient(135deg, #316879, #3E8FA6); border-color: #316879;
  box-shadow: 0 4px 12px rgba(49, 104, 121, 0.30);
}
.st-key-nav [data-selected="true"] p, .st-key-chart_view [data-selected="true"] p,
.st-key-nav label:has(input:checked) p, .st-key-chart_view label:has(input:checked) p {
  color: #FFFFFF !important; font-weight: 700;
}

/* Cards with colorful gradient borders */
[class*="st-key-card_"] {
  border: 3px solid transparent; border-radius: 18px; padding: 18px 22px 14px;
  box-shadow: 0 8px 24px rgba(49, 104, 121, 0.12);
  background: linear-gradient(#FFFFFF, #FFFFFF) padding-box,
              linear-gradient(135deg, #316879, #7FE7DC 55%, #F47A60) border-box;
}
.st-key-card_forecast, .st-key-card_earnings_hist {
  background: linear-gradient(#FFFFFF, #FFFFFF) padding-box,
              linear-gradient(135deg, #F47A60, #FFB29E 40%, #7FE7DC) border-box;
}
.st-key-card_news {
  background: linear-gradient(#FFFFFF, #FFFFFF) padding-box,
              linear-gradient(135deg, #7FE7DC, #316879) border-box;
}

/* Number tiles */
[data-testid="stMetric"] {
  background: linear-gradient(135deg, rgba(127, 231, 220, 0.20), rgba(255, 255, 255, 0.95));
  border: 2px solid rgba(127, 231, 220, 0.85); border-left: 7px solid #316879;
  border-radius: 14px; padding: 12px 16px;
}
[data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"] { border-left-color: #7FE7DC; }
[data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"] {
  border-left-color: #F47A60; border-color: rgba(244, 122, 96, 0.55);
  background: linear-gradient(135deg, rgba(244, 122, 96, 0.12), rgba(255, 255, 255, 0.95));
}
[data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"] { border-left-color: #8FA3A6; border-color: #CED7D8; }

/* Forms, expanders, tables, tabs, messages */
[data-testid="stForm"] {
  border: 2.5px solid #7FE7DC !important; border-radius: 16px; background: #FFFFFF;
  box-shadow: 0 6px 18px rgba(49, 104, 121, 0.10);
}
[data-testid="stExpander"] details { border: 2px solid #7FE7DC; border-radius: 14px; background: #FFFFFF; }
[data-testid="stDataFrame"] { border: 2px solid #7FE7DC; border-radius: 12px; overflow: hidden; }
[data-baseweb="tab-list"] { border-bottom: 3px solid #7FE7DC; }
[data-testid="stAlert"] { border-left: 6px solid #316879; border-radius: 12px; }

/* Buttons */
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
  background: linear-gradient(135deg, #316879, #3E8FA6); border: none;
  box-shadow: 0 4px 12px rgba(49, 104, 121, 0.28);
}
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"] {
  border: 2px solid #316879; color: #316879; background: #FFFFFF;
}

/* Headlines */
.news-today { background: #F47A60; color: #FFFFFF; font-size: 11px; font-weight: 700;
              border-radius: 6px; padding: 1px 7px; margin-right: 6px; }
</style>
"""

# view -> (kind, period or months, interval)
CHART_VIEWS = {
    "1D": ("intraday", "1d", "2m"),
    "1W": ("intraday", "5d", "15m"),
    "1M": ("intraday", "1mo", "60m"),
    "3M": ("daily", 3, None),
    "6M": ("daily", 6, None),
    "YTD": ("ytd", None, None),
    "1Y": ("daily", 12, None),
    "5Y": ("daily", 60, None),
    "10Y": ("daily", 120, None),
}

ECONOMIC_SERIES = {
    "CPI inflation (% vs. a year ago)": ("CPIAUCSL", "yoy"),
    "Unemployment rate (%)": ("UNRATE", "level"),
    "Federal funds rate (%)": ("FEDFUNDS", "level"),
    "10-year Treasury yield (%)": ("DGS10", "level"),
    "Real GDP growth (% annualized)": ("A191RL1Q225SBEA", "level"),
}


# ---------- Cached data ----------

@st.cache_data(ttl=86400, show_spinner=False)
def cached_sp500() -> pd.DataFrame:
    return load_sp500()


@st.cache_data(ttl=900, show_spinner=False)
def cached_prices(symbol: str) -> pd.DataFrame:
    return get_prices(symbol, period="max")


@st.cache_data(ttl=60, show_spinner=False)
def cached_intraday(symbol: str, period: str, interval: str) -> pd.DataFrame:
    return get_intraday(symbol, period, interval)


@st.cache_data(ttl=20, show_spinner=False)
def cached_quote(symbol: str):
    return get_live_quote(symbol)


@st.cache_data(ttl=600, show_spinner=False)
def cached_news(symbol: str) -> list:
    return get_news(symbol, count=20)


@st.cache_data(ttl=900, show_spinner=False)
def cached_earnings(symbol: str) -> pd.DataFrame:
    return get_earnings_dates(symbol)


@st.cache_data(ttl=900, show_spinner=False)
def cached_next_earnings(symbol: str):
    return get_next_earnings(symbol, cached_earnings(symbol))


@st.cache_data(ttl=3600, show_spinner=False)
def cached_fred(series_id: str) -> pd.Series:
    return get_fred_series(series_id)


@st.cache_resource(show_spinner=False)
def cached_bundle():
    return load_bundle()


# ---------- Helpers ----------

def company_info(symbol: str) -> dict:
    table = cached_sp500()
    match = table[table["symbol"] == symbol]
    if match.empty:
        return {"symbol": symbol, "name": symbol, "sector": "", "industry": ""}
    return match.iloc[0].to_dict()


def analyze(symbol: str) -> dict:
    """Everything the stock page and watchlist need for one stock."""
    prices = cached_prices(symbol)
    market = cached_prices("SPY")
    moves = compute_earnings_moves(prices, market, cached_earnings(symbol))
    next_ts = cached_next_earnings(symbol)
    vol = current_volatility(prices)
    stock_forecast = expected_move(moves, vol)
    features = upcoming_features(prices, market, moves, next_ts, company_info(symbol)["sector"])
    return {
        "prices": prices,
        "moves": moves,
        "next_ts": next_ts,
        "vol": vol,
        "stock_forecast": stock_forecast,
        "model_forecast": predict(cached_bundle(), features),
    }


def days_until(ts) -> int:
    return int((ts.normalize() - now_market_time().normalize()).days)


def when_text(ts) -> str:
    days = days_until(ts)
    if days <= 0:
        return "today"
    return "tomorrow" if days == 1 else f"in {days} days"


def pct(value, digits: int = 0, sign: bool = False) -> str:
    if value is None or pd.isna(value):
        return "n/a"
    return f"{value:+.{digits}f}%" if sign else f"{value:.{digits}f}%"


def note_metric(container, label: str, value: str, note: str) -> None:
    """A number tile with a grey note underneath (no up/down arrow)."""
    try:
        container.metric(label, value, note, delta_color="off", delta_arrow="off")
    except TypeError:  # older Streamlit without delta_arrow
        container.metric(label, value, note, delta_color="off")


def count_visit(page_path: str, title: str) -> None:
    """Visitor counter (GoatCounter). Adds an invisible 1-pixel image that tells GoatCounter
    a page was viewed. Turned on by adding [analytics] goatcounter_code to the app's secrets.
    Only counts when the visitor moves to a different page, not on every button click."""
    try:
        code = str(st.secrets["analytics"]["goatcounter_code"]).strip().lower()
    except Exception:
        return
    if not re.match(r"^[a-z0-9-]{2,50}$", code):
        return
    if st.session_state.get("last_counted_page") == page_path:
        return
    st.session_state["last_counted_page"] = page_path
    url = f"https://{code}.goatcounter.com/count?p={quote(page_path)}&t={quote(title)}"
    st.markdown(
        f'<img src="{url}" width="1" height="1" alt="" '
        'style="position:absolute;width:1px;height:1px;opacity:0;pointer-events:none">',
        unsafe_allow_html=True,
    )


def get_webhook_url() -> str:
    try:
        value = st.secrets["DISCORD_WEBHOOK_URL"]
    except Exception:
        value = os.environ.get("DISCORD_WEBHOOK_URL", "")
    return str(value).strip()


# ---------- Stock page pieces ----------

def live_price(symbol: str) -> None:
    quote = cached_quote(symbol)
    if quote is None:
        st.info("Live price unavailable right now.")
        return
    status = "Market open, updates every 30 seconds" if is_market_open() else "Market closed, showing last price"
    c1, c2 = st.columns([1, 2])
    c1.metric(
        "Price", f"${quote['price']:,.2f}",
        f"{quote['change']:+.2f} ({quote['change_pct']:+.2f}%) today",
    )
    c2.caption(f"{status}. As of {quote['as_of']:%I:%M:%S %p} New York time.")


def price_chart(symbol: str, prices: pd.DataFrame) -> None:
    view = st.radio("Chart range", list(CHART_VIEWS), index=6, horizontal=True,
                    label_visibility="collapsed", key="chart_view")
    kind, setting, interval = CHART_VIEWS[view]

    data = pd.DataFrame()
    intraday = kind == "intraday"
    if intraday:
        data = cached_intraday(symbol, setting, interval)
        if data.empty:  # fall back to daily data
            intraday = False
            days = {"1d": 2, "5d": 7, "1mo": 31}[setting]
            data = prices[prices.index >= prices.index[-1] - pd.Timedelta(days=days)]
    elif kind == "ytd":
        data = prices[prices.index >= pd.Timestamp(year=prices.index[-1].year, month=1, day=1)]
    else:
        data = prices[prices.index >= prices.index[-1] - pd.DateOffset(months=setting)]

    if data.empty:
        st.info("No chart data for this range.")
        return

    first, last = float(data["Close"].iloc[0]), float(data["Close"].iloc[-1])
    if view == "1D":
        quote = cached_quote(symbol)
        if quote:
            first, last = quote["previous_close"], quote["price"]
    change = (last / first - 1) * 100 if first else 0.0
    color = UP_COLOR if change >= 0 else DOWN_COLOR
    st.markdown(f"**{view} change:** <span style='color:{color};font-weight:700'>{change:+.2f}%</span>",
                unsafe_allow_html=True)

    low, high = float(data["Close"].min()), float(data["Close"].max())
    if view == "1D":
        low, high = min(low, first), max(high, first)
    span = (high - low) or high * 0.01
    floor = low - span * 0.08
    fig = go.Figure()
    # Invisible baseline so the mint shading only fills down to just below the lowest price.
    fig.add_trace(go.Scatter(x=data.index, y=[floor] * len(data), mode="lines", line=dict(width=0),
                             hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=data.index, y=data["Close"], mode="lines", fill="tonexty",
                             fillcolor="rgba(127, 231, 220, 0.28)", line=dict(color=LINE_COLOR, width=2.4),
                             hovertemplate="%{x}<br>$%{y:,.2f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[data.index[-1]], y=[float(data["Close"].iloc[-1])], mode="markers",
                             marker=dict(color=CORAL, size=10, line=dict(color="white", width=2)),
                             hoverinfo="skip", showlegend=False))
    fig.update_yaxes(range=[floor, high + span * 0.06])
    if view == "1D":
        fig.add_hline(y=first, line=dict(color="#8FA3A6", dash="dot", width=1))
    breaks = [dict(bounds=["sat", "mon"])]
    if intraday:
        breaks.append(dict(bounds=[16, 9.5], pattern="hour"))
    fig.update_xaxes(rangebreaks=breaks, showgrid=False)
    fig.update_yaxes(gridcolor="#E3ECEC", tickprefix="$")
    fig.update_layout(template="plotly_white", height=380, margin=dict(l=10, r=10, t=10, b=10),
                      paper_bgcolor="white", plot_bgcolor="white", showlegend=False,
                      hoverlabel=dict(bgcolor=TEAL, font_color="white"))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def forecast_section(symbol: str, result: dict) -> None:
    st.subheader("Next earnings forecast")
    next_ts, model_fc, stock_fc = result["next_ts"], result["model_forecast"], result["stock_forecast"]

    c1, c2, c3, c4 = st.columns(4)
    if next_ts is not None:
        note_metric(c1, "Next earnings", next_ts.strftime("%b %d, %Y"),
                    f"{when_text(next_ts)}, {timing_label(next_ts).lower()}")
    else:
        c1.metric("Next earnings", "Not announced")

    if model_fc:
        c2.metric("Chance of beating EPS estimate", pct(model_fc.get("p_beat")))
        c3.metric("Chance it's up 2 days later", pct(model_fc.get("p_up")))
        c4.metric("Expected 2-day move size", f"±{model_fc['expected_move']:.1f}%" if "expected_move" in model_fc else "n/a")
        st.caption("Source: machine-learning model trained on S&P 500 earnings history (see Prediction model page).")
    elif stock_fc:
        c2.metric("Beat rate (last reports)", pct(stock_fc["beat_share"]))
        c3.metric("Up 2 days later (last reports)", pct(stock_fc["up_share"]))
        c4.metric("Expected 2-day move size", f"±{stock_fc['expected']:.1f}%")
        st.caption(f"Source: this stock's last {stock_fc['n_events']} reports. "
                   "Train the S&P 500 model for machine-learning forecasts (see Prediction model page).")
    else:
        st.info("Not enough earnings history for a forecast.")

    if model_fc and stock_fc:
        st.caption(
            f"For comparison, {symbol}'s own last {stock_fc['n_events']} reports: beat {pct(stock_fc['beat_share'])} "
            f"of the time, up 2 days later {pct(stock_fc['up_share'])}, volatility-scaled move ±{stock_fc['expected']:.1f}% "
            f"(typical range ±{stock_fc['low']:.1f}% to ±{stock_fc['high']:.1f}%)."
        )


def style_result(value):
    if value in ("Beat", "Up"):
        return f"color: {TEAL}; background-color: rgba(127, 231, 220, 0.30); font-weight: 700"
    if value in ("Miss", "Down"):
        return "color: #C9533A; background-color: rgba(244, 122, 96, 0.20); font-weight: 700"
    return ""


def earnings_section(symbol: str, moves: pd.DataFrame) -> None:
    st.subheader("Earnings history (last 10 years)")
    if moves.empty:
        st.info("No earnings history available for this stock.")
        return

    cutoff = (now_market_time() - pd.DateOffset(years=10)).date()
    recent = moves[moves["date"] >= cutoff]
    summary = earnings_summary(recent)

    c1, c2, c3, c4 = st.columns(4)
    note_metric(c1, "Beat rate", pct(summary["beat_rate"]), f"{summary['reports']} reports")
    c2.metric("Average 2-day move", f"±{summary['avg_abs_move']:.1f}%" if pd.notna(summary["avg_abs_move"]) else "n/a")
    note_metric(c3, "Up 2 days after a beat", pct(summary["up_after_beat"]),
                f"avg move {pct(summary['avg_move_after_beat'], 1, sign=True)}")
    note_metric(c4, "Up 2 days after a miss", pct(summary["up_after_miss"]),
                f"avg move {pct(summary['avg_move_after_miss'], 1, sign=True)}")

    chart = recent.dropna(subset=["move_pct"]).tail(40)
    if not chart.empty:
        fig = go.Figure(go.Bar(
            x=chart["date"].astype(str), y=chart["move_pct"],
            marker_color=[UP_COLOR if v > 0 else DOWN_COLOR for v in chart["move_pct"]],
            customdata=chart["result"], hovertemplate="%{x}<br>%{y:+.2f}%<br>%{customdata}<extra></extra>",
        ))
        fig.update_layout(template="plotly_white", height=260, margin=dict(l=10, r=10, t=10, b=10),
                          yaxis_title="2-day move (%)", paper_bgcolor="white", plot_bgcolor="white",
                          bargap=0.35)
        fig.update_traces(marker_line_width=0)
        fig.update_yaxes(gridcolor="#E3ECEC", zerolinecolor=GREY)
        fig.update_xaxes(type="category", showgrid=False)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    table = recent.iloc[::-1][[
        "date", "timing", "eps_estimate", "eps_actual", "surprise_pct", "result",
        "move_1d_pct", "move_pct", "direction", "abnormal_pct",
    ]].rename(columns={
        "date": "Date", "timing": "Timing", "eps_estimate": "EPS estimate", "eps_actual": "EPS actual",
        "surprise_pct": "Surprise (%)", "result": "Result", "move_1d_pct": "Next-day move (%)",
        "move_pct": "2-day move (%)", "direction": "2 days after", "abnormal_pct": "Abnormal 2-day move (%)",
    })
    styled = table.style.format(precision=2, na_rep="").map(style_result, subset=["Result", "2 days after"])
    st.dataframe(styled, hide_index=True, width="stretch")
    with st.expander("What do these columns mean?"):
        st.markdown(
            "- **Result**: Beat, Met, or Miss compared with analysts' EPS estimate.\n"
            "- **Next-day / 2-day move**: change from the last close before the report to the close "
            "1 or 2 trading days after it.\n"
            "- **2 days after**: whether the stock was up or down after those 2 days.\n"
            "- **Abnormal 2-day move**: the 2-day move minus the part explained by the overall market "
            "(beta × S&P 500 move). This isolates the effect of the earnings report itself."
        )


def news_section(symbol: str) -> None:
    st.subheader("Headlines")
    articles = cached_news(symbol)
    if not articles:
        st.info("No recent headlines found.")
        return
    today = now_market_time().date()
    cutoff = now_market_time() - pd.Timedelta(days=14)
    recent = [a for a in articles if a["published"] is None or a["published"] >= cutoff][:12]
    if not recent:
        recent = articles[:5]
    todays = sum(1 for a in recent if a["published"] is not None and a["published"].date() == today)
    st.caption(f"{todays} headline{'s' if todays != 1 else ''} today.")

    def show(article) -> None:
        link = safe_url(article["link"])
        if not link:
            return  # skip anything that isn't a normal web link
        title = safe_markdown(article["title"])
        when = ""
        is_today = article["published"] is not None and article["published"].date() == today
        if article["published"] is not None:
            when = f"{article['published']:%I:%M %p}" if is_today else article["published"].strftime("%b %d, %I:%M %p")
        meta = safe_html(" · ".join(part for part in [article["publisher"], when] if part))
        tag = "<span class='news-today'>Today</span>" if is_today else ""
        st.markdown(f"**[{title}](<{link}>)**  \n<small>{tag}{meta}</small>", unsafe_allow_html=True)

    for article in recent[:5]:
        show(article)
    if len(recent) > 5:
        with st.expander(f"More headlines ({len(recent) - 5})"):
            for article in recent[5:]:
                show(article)


# ---------- Watchlists ----------
# Three modes:
# - Logged in: the user's own watchlists, saved in Supabase.
# - Guest: one watchlist kept only for this visit.
# - Running on your own computer with accounts not set up: one watchlist saved in watchlist.json.

def is_local() -> bool:
    """True when the app runs on your own computer (not the public website)."""
    try:
        host = (urlparse(st.context.url or "").hostname or "").lower()
    except Exception:
        return False
    return host in ("localhost", "127.0.0.1", "::1")


def guest_session_only() -> bool:
    """Visitors to the public site can't change the shared watchlist.json file."""
    return accounts_enabled() or not is_local()


def get_lists(profile: dict | None) -> list[dict]:
    if profile:
        if "lists_cache" not in st.session_state:
            try:
                st.session_state["lists_cache"] = get_store().list_watchlists(profile["id"])
            except Exception:
                st.error("Could not load your watchlists right now. Please try again in a moment.")
                return []
        return st.session_state["lists_cache"]
    if guest_session_only():
        if "guest_list" not in st.session_state:
            base = load_settings()
            st.session_state["guest_list"] = {
                "id": "guest", "name": "Guest watchlist", "tickers": base["tickers"], "alert_days": base["alert_days"],
            }
        return [st.session_state["guest_list"]]
    return [{"id": "local", "name": "Watchlist", **load_settings()}]


def active_list(lists: list[dict]) -> dict | None:
    wanted = st.session_state.get("active_watchlist_id")
    for item in lists:
        if item["id"] == wanted:
            return item
    return lists[0] if lists else None


def save_list(profile: dict | None, watchlist: dict, *, tickers=None, alert_days=None, name=None) -> None:
    """Save changes. Raises AccountError (show to user) or another error (connection problem)."""
    if profile:
        get_store().update_watchlist(profile["id"], watchlist["id"], name=name, tickers=tickers, alert_days=alert_days)
        st.session_state.pop("lists_cache", None)
    elif watchlist["id"] == "guest":
        if tickers is not None:
            watchlist["tickers"] = clean_tickers(tickers)
        if alert_days is not None:
            watchlist["alert_days"] = clean_alert_days(alert_days) or watchlist["alert_days"]
    else:
        save_settings(
            tickers if tickers is not None else watchlist["tickers"],
            alert_days if alert_days is not None else watchlist["alert_days"],
        )


def list_picker(lists: list[dict], label: str, key: str) -> dict | None:
    """A dropdown to choose the active watchlist (only shown when there is more than one)."""
    if len(lists) <= 1:
        return active_list(lists)
    ids = [w["id"] for w in lists]
    names = {w["id"]: f"{w['name']} ({len(w['tickers'])})" for w in lists}
    current = active_list(lists)["id"]
    chosen = st.selectbox(label, ids, index=ids.index(current), format_func=names.get, key=key)
    st.session_state["active_watchlist_id"] = chosen
    return next(w for w in lists if w["id"] == chosen)


# ---------- Pages ----------

def page_stock(profile: dict | None) -> None:
    companies = cached_sp500()
    symbols = companies["symbol"].tolist()
    labels = {row.symbol: f"{row.symbol} · {row.name}" for row in companies.itertuples(index=False)}

    # Remember the chosen stock even after visiting other pages.
    lists = get_lists(profile)
    current = st.session_state.get("selected_symbol")
    if current not in symbols:
        watched = active_list(lists)["tickers"] if lists else []
        first_watch = next((t for t in watched if t in symbols), None)
        current = first_watch or ("AAPL" if "AAPL" in symbols else symbols[0])

    symbol = st.selectbox(
        "Search the S&P 500", symbols, index=symbols.index(current),
        format_func=lambda s: labels.get(s, s),
    )
    st.session_state["selected_symbol"] = symbol
    info = company_info(symbol)

    head, side = st.columns([3, 1])
    head.header(f"{safe_markdown(info['name'])} ({safe_markdown(symbol)})")
    if info["sector"]:
        head.caption(f"{safe_markdown(info['sector'])} · {safe_markdown(info['industry'])}")
    with side:
        target = list_picker(lists, "Watchlist", key="add_target") if lists else None
        if target is not None:
            if symbol in target["tickers"]:
                st.button(f"On {safe_markdown(target['name'])}", disabled=True, width="stretch")
            elif st.button("Add to watchlist", width="stretch"):
                if len(target["tickers"]) >= MAX_TICKERS:
                    st.warning(f"This watchlist is full ({MAX_TICKERS} stocks).")
                else:
                    try:
                        save_list(profile, target, tickers=target["tickers"] + [symbol])
                        st.rerun()
                    except AccountError as error:
                        st.warning(str(error))
                    except Exception:
                        st.error("Could not save right now. Please try again.")
        if accounts_enabled() and not profile:
            st.caption("Log in on the Account page to save watchlists.")

    # Refreshes every 30 seconds (prices only change while the market is open).
    st.fragment(live_price, run_every=30)(symbol)

    with st.spinner(f"Loading {symbol}..."):
        result = analyze(symbol)
    prices = result["prices"]
    if prices.empty:
        st.warning(f"Could not load price data for {symbol} right now. Try again in a minute.")
        return

    with st.container(key="card_chart"):
        price_chart(symbol, prices)
    with st.container(key="card_forecast"):
        forecast_section(symbol, result)
    with st.container(key="card_news"):
        news_section(symbol)
    with st.container(key="card_earnings_hist"):
        earnings_section(symbol, result["moves"])

    with st.expander("How accurate is the per-stock move forecast for this stock?"):
        table, summary = backtest(result["moves"])
        if summary is None:
            st.info("Not enough earnings history to test yet.")
        else:
            b1, b2, b3 = st.columns(3)
            b1.metric("Baseline average error", f"{summary['baseline_mae']:.2f} pts")
            b2.metric("Volatility-scaled average error", f"{summary['model_mae']:.2f} pts",
                      f"{summary['improvement_pct']:+.0f}% vs baseline", delta_color="off")
            b3.metric("Reports where it was closer", pct(summary["model_wins_pct"]))
            st.caption(f"Tested on {summary['tests']} past reports, each using only earlier data. "
                       "Baseline = average of past 2-day moves.")
            st.dataframe(table.iloc[::-1].round(2), hide_index=True, width="stretch")
    st.caption(DISCLAIMER)


def page_upcoming(profile: dict | None) -> None:
    st.header("Upcoming catalysts")
    st.caption("Next earnings report for every stock on your watchlist.")
    lists = get_lists(profile)
    watchlist = list_picker(lists, "Watchlist", key="upcoming_list")
    if watchlist is None:
        return
    tickers, alert_days = watchlist["tickers"], watchlist["alert_days"]
    if not tickers:
        st.info("This watchlist is empty. Add stocks from the Stocks page or the Watchlists page.")
        return

    rows = []
    progress = st.progress(0.0, text="Loading watchlist...")
    for i, ticker in enumerate(tickers, start=1):
        result = analyze(ticker)
        next_ts, model_fc, stock_fc = result["next_ts"], result["model_forecast"], result["stock_forecast"]
        move = (model_fc or {}).get("expected_move", stock_fc["expected"] if stock_fc else None)
        p_beat = (model_fc or {}).get("p_beat", stock_fc["beat_share"] if stock_fc else None)
        p_up = (model_fc or {}).get("p_up", stock_fc["up_share"] if stock_fc else None)
        d = days_until(next_ts) if next_ts is not None else None
        rows.append({
            "Ticker": ticker,
            "Earnings date": next_ts.strftime("%a %b %d, %Y") if next_ts is not None else "Not announced",
            "Timing": timing_label(next_ts) if next_ts is not None else "",
            "Days away": d,
            "Expected 2-day move": f"±{move:.1f}%" if move is not None else "n/a",
            "Chance of beat": pct(p_beat),
            "Chance up after 2 days": pct(p_up),
            "Alert scheduled": "Yes" if d is not None and d in alert_days else "",
        })
        progress.progress(i / len(tickers), text=f"Loaded {ticker}")
    progress.empty()

    table = pd.DataFrame(rows)
    table["Days away"] = pd.to_numeric(table["Days away"], errors="coerce").astype("Int64")
    table = table.sort_values("Days away", na_position="last")
    st.dataframe(table, hide_index=True, width="stretch")
    source = "S&P 500 model" if cached_bundle() else "each stock's own history"
    st.caption(f"Forecasts from {source}. {DISCLAIMER}")


def page_model() -> None:
    st.header("Prediction model")
    bundle = cached_bundle()
    if bundle is None:
        metrics = None
        if METRICS_PATH.exists():
            try:
                metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
            except ValueError:
                metrics = None
        if metrics is None:
            st.info(
                "The model hasn't been trained yet. Until then, each stock page uses that stock's own history.\n\n"
                "To train it: in your GitHub repo, open **Actions**, choose **Build dataset and train model**, "
                "and click **Run workflow** (about 30-45 minutes). Or run `python build_dataset.py` and then "
                "`python train_model.py` on your computer."
            )
            return
        st.warning("Found test results but couldn't load the model file. Re-run the training workflow.")
        bundle = metrics

    st.write(
        f"Trained on **{bundle['n_reports']:,} earnings reports** from **{bundle['n_stocks']} S&P 500 stocks** "
        f"({bundle['first_date']} to {bundle['last_date']}). Last trained {bundle['trained_at']}."
    )
    st.caption(
        f"Honest test: the models were trained only on reports before {bundle['test_start']}, then graded on "
        "every report after that date, which they had never seen."
    )

    metrics = bundle.get("metrics", {})
    blocks = [
        ("beat", "Will the company beat the EPS estimate?"),
        ("up", "Will the stock be up 2 trading days later?"),
        ("move", "How big will the 2-day move be?"),
    ]
    for key, question in blocks:
        if key not in metrics:
            continue
        m = metrics[key]
        st.subheader(question)
        if key == "move":
            c1, c2, c3 = st.columns(3)
            c1.metric("Model average error", f"{m['model_mae']:.2f} pts")
            c2.metric("Baseline average error", f"{m['baseline_mae']:.2f} pts")
            c3.metric("Average actual move", f"±{m['average_actual_move']:.2f}%")
            st.caption("Baseline = the stock's average move over its last 8 reports.")
        else:
            c1, c2, c3 = st.columns(3)
            c1.metric("Model accuracy", pct(m["model_accuracy"], 1))
            c2.metric("Always guessing the most common answer", pct(m["always_guess_majority_accuracy"], 1))
            auc = m.get("model_auc")
            note_metric(c3, "Ranking skill (AUC)", f"{auc:.3f}" if auc is not None else "n/a",
                        f"baseline {m['baseline_auc']:.3f}" if m.get("baseline_auc") is not None else "")
            st.caption("AUC of 0.5 means no better than a coin flip; 1.0 would be perfect. "
                       f"Actual rate in the test period: {m['actual_rate']:.1f}%.")
        importance = bundle.get("importance", {}).get(key)
        if importance:
            imp = pd.DataFrame(importance).iloc[::-1]
            fig = go.Figure(go.Bar(x=imp["importance"], y=imp["feature"], orientation="h", marker_color=TEAL))
            fig.update_layout(template="plotly_white", height=300, margin=dict(l=10, r=10, t=30, b=10),
                              title="What the model relies on most", paper_bgcolor="white", plot_bgcolor="white")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    conditional = bundle.get("conditional", {})
    if conditional:
        st.subheader("Across the S&P 500")
        for result, stats in conditional.items():
            st.write(f"After a **{result.lower()}**, stocks were up 2 days later **{stats['up_pct']:.0f}%** of the time "
                     f"(average move {stats['avg_move_pct']:+.2f}%, {stats['reports']:,} reports).")
    st.caption(DISCLAIMER)


def page_economy() -> None:
    st.header("Economic data")
    st.caption("Source: Federal Reserve Bank of St. Louis (FRED).")
    choice = st.selectbox("Indicator", list(ECONOMIC_SERIES))
    years = st.slider("Years to show", min_value=1, max_value=30, value=10)
    series_id, transform = ECONOMIC_SERIES[choice]

    with st.spinner("Loading data..."):
        series = cached_fred(series_id)
    if series.empty:
        st.warning("Could not load this data right now. Try again later.")
        return
    if transform == "yoy":
        series = (series / series.shift(12) - 1).mul(100).dropna()
        if series.empty:
            st.warning("Not enough data to calculate this indicator.")
            return

    latest = float(series.iloc[-1])
    previous = float(series.iloc[-2]) if len(series) > 1 else latest
    c1, c2 = st.columns(2)
    c1.metric("Latest", f"{latest:.2f}", f"{latest - previous:+.2f} vs. previous", delta_color="off")
    c2.metric("As of", series.index[-1].strftime("%b %d, %Y"))

    shown = series[series.index >= series.index[-1] - pd.DateOffset(years=years)]
    fig = go.Figure(go.Scatter(x=shown.index, y=shown.values, mode="lines", line=dict(color=LINE_COLOR, width=1.6)))
    fig.update_layout(template="plotly_white", height=380, margin=dict(l=10, r=10, t=10, b=10),
                      paper_bgcolor="white", plot_bgcolor="white")
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#eeeeee")
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def _edit_form(profile: dict | None, watchlist: dict) -> None:
    companies = cached_sp500()
    labels = {row.symbol: f"{row.symbol} · {row.name}" for row in companies.itertuples(index=False)}
    current = list(watchlist["tickers"])
    # Every S&P 500 company, plus anything already on the list that isn't in the index anymore.
    options = companies["symbol"].tolist() + [t for t in current if t not in labels]
    with st.form(f"edit_{watchlist['id']}"):
        picked = st.multiselect(
            f"Stocks (up to {MAX_TICKERS})", options=options, default=current,
            format_func=lambda s: labels.get(s, s), max_selections=MAX_TICKERS,
            placeholder="Type a company name or ticker, e.g. Apple or AAPL",
            key=f"tickers_{watchlist['id']}",
        )
        alert_days = st.multiselect(
            "Send an alert this many days before earnings",
            options=ALERT_DAY_OPTIONS,
            default=[d for d in watchlist["alert_days"] if d in ALERT_DAY_OPTIONS],
            format_func=lambda d: "Day of" if d == 0 else f"{d} day{'s' if d > 1 else ''} before",
        )
        submitted = st.form_submit_button("Save", type="primary")
    if not submitted:
        return
    tickers = clean_tickers(picked)
    if not alert_days:
        st.error("Pick at least one alert time.")
        return
    try:
        save_list(profile, watchlist, tickers=tickers, alert_days=alert_days)
    except AccountError as error:
        st.error(str(error))
        return
    except Exception:
        st.error("Could not save right now. Please try again.")
        return
    st.success(f"Saved {len(tickers)} stock{'s' if len(tickers) != 1 else ''}.")


def page_watchlists(profile: dict | None) -> None:
    st.header("Watchlists & alerts")
    lists = get_lists(profile)

    if profile:
        if not lists:
            return
        watchlist = list_picker(lists, "Watchlist", key="manage_list")
        _edit_form(profile, watchlist)

        with st.expander("Rename or delete this watchlist"):
            with st.form("rename_form"):
                new_name = st.text_input("Name", value=watchlist["name"], max_chars=40)
                if st.form_submit_button("Rename"):
                    try:
                        save_list(profile, watchlist, name=new_name)
                        st.rerun()
                    except AccountError as error:
                        st.error(str(error))
                    except Exception:
                        st.error("Could not save right now. Please try again.")
            confirm = st.checkbox(f"Yes, delete \"{safe_markdown(watchlist['name'])}\"")
            if st.button("Delete watchlist", disabled=not confirm):
                try:
                    get_store().delete_watchlist(profile["id"], watchlist["id"])
                    st.session_state.pop("lists_cache", None)
                    st.session_state.pop("active_watchlist_id", None)
                    st.rerun()
                except AccountError as error:
                    st.error(str(error))
                except Exception:
                    st.error("Could not delete right now. Please try again.")

        st.subheader("New watchlist")
        with st.form("new_list_form", clear_on_submit=True):
            name = st.text_input("Name", placeholder="e.g. Tech earnings", max_chars=40)
            if st.form_submit_button("Create"):
                try:
                    created = get_store().create_watchlist(profile["id"], name)
                    st.session_state.pop("lists_cache", None)
                    st.session_state["active_watchlist_id"] = created["id"]
                    st.rerun()
                except AccountError as error:
                    st.error(str(error))
                except Exception:
                    st.error("Could not create it right now. Please try again.")

        st.divider()
        st.subheader("Alerts")
        if profile.get("discord_webhook"):
            st.write("Discord alerts are **on** for all your watchlists. Change this on the Account page.")
        else:
            st.write("Discord alerts are **off**. Add a Discord webhook on the Account page to turn them on.")
        return

    if accounts_enabled():
        st.info("You're browsing as a guest, so this watchlist only lasts for this visit. "
                "Log in on the Account page to save watchlists and get alerts.")
        _edit_form(None, lists[0])
        return
    if guest_session_only():
        st.info("Changes here only last for this visit. To save watchlists, set up accounts (see SETUP_ACCOUNTS.md) "
                "or edit watchlist.json in your GitHub repo.")
        _edit_form(None, lists[0])
        return

    # On your own computer with accounts not set up: the single watchlist saved in watchlist.json.
    _edit_form(None, lists[0])
    st.divider()
    st.subheader("Discord alerts")
    st.markdown(
        "Alerts are sent by `alerts.py`, which GitHub Actions runs once a day. It reads `watchlist.json` "
        "in your GitHub repo. Settings saved on the live website are not written back to GitHub, so after "
        "changing your watchlist here, copy this into `watchlist.json` in the repo:"
    )
    st.code(json.dumps(load_settings(), indent=2), language="json")
    webhook_url = get_webhook_url()
    if not webhook_url:
        st.info("No Discord webhook connected. Add DISCORD_WEBHOOK_URL to the app's secrets to test alerts here.")
    elif st.button("Send test alert"):
        wait = blocked("resend_email", "test_alert")
        if wait:
            st.error(wait)
            return
        record("resend_email", "test_alert")
        try:
            response = requests.post(
                webhook_url, timeout=15, allow_redirects=False,
                json={"content": "Test alert: your earnings alerts are connected.", "allowed_mentions": {"parse": []}},
            )
            response.raise_for_status()
            st.success("Test alert sent. Check Discord.")
        except requests.RequestException as error:
            st.error(f"Could not send: {error}")


def page_account(identity: dict | None, profile: dict | None) -> None:
    if profile:
        account_settings(profile)
    else:
        login_screen()


# ---------- Layout ----------

PAGES = ["Stocks", "Upcoming catalysts", "Prediction model", "Economic data", "Watchlists & alerts", "Education", "Account"]

identity = current_identity() if accounts_enabled() else None
profile = current_profile() if identity else None

if identity and profile is None and "profile_lookup_failed" not in st.session_state:
    # Logged in for the first time: choose a username before anything else.
    choose_username_screen(identity)
    st.stop()

st.markdown(APP_CSS, unsafe_allow_html=True)

with st.container(key="topbar"):
    page = st.radio("Go to", PAGES, horizontal=True, label_visibility="collapsed", key="nav")
    with st.container(key="topbar_status"):
        if profile:
            st.caption(f"Logged in as **{safe_markdown(profile['username'])}**")

PAGE_PATHS = {
    "Stocks": "/stocks", "Upcoming catalysts": "/upcoming", "Prediction model": "/model",
    "Economic data": "/economy", "Watchlists & alerts": "/watchlists", "Education": "/education", "Account": "/account",
}
if page == "Stocks":
    page_stock(profile)
elif page == "Upcoming catalysts":
    page_upcoming(profile)
elif page == "Prediction model":
    page_model()
elif page == "Economic data":
    page_economy()
elif page == "Watchlists & alerts":
    page_watchlists(profile)
elif page == "Education":
    page_education(profile)
else:
    page_account(identity, profile)

# Count the visit last, once the page knows which stock is shown.
visit_path = PAGE_PATHS.get(page, "/")
if page == "Stocks" and st.session_state.get("selected_symbol"):
    visit_path = f"/stocks/{st.session_state['selected_symbol']}"
elif page == "Education":
    visit_path = current_lesson_path()
count_visit(visit_path, page)
