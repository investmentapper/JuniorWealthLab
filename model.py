"""Earnings analysis: how each stock reacted to every past report.

For every report this measures:
- Result: did the company beat, meet, or miss the EPS estimate?
- Next-day move and 2-day move: from the last close before the news to the
  close 1 and 2 trading days after it.
- Abnormal 2-day move: the 2-day move minus the part explained by the overall
  market (event-study method: move - beta x market move).
- Features known BEFORE the report (past beat rate, run-up, volatility, ...),
  which the prediction models in ml.py learn from.

It also has a simple per-stock forecast of the size of the next move,
plus an honest backtest of that forecast.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

AFTER_CLOSE_HOUR = 12      # reports at or after 12:00 are treated as after the close
VOL_WINDOW = 20            # trading days used to measure "normal" volatility
MIN_VOL_DAYS = 15
BETA_WINDOW = 250          # about 1 year of trading days
BETA_GAP = 5
MIN_BETA_DAYS = 60
MAX_WINDOW_DAYS = 6        # skip events where price data has a gap around the report
HISTORY_EVENTS = 8         # past reports used for "prior" features
SQRT2 = float(np.sqrt(2))
RESULTS = ("Beat", "Met", "Miss")

MOVE_COLUMNS = [
    "date", "timing", "eps_estimate", "eps_actual", "surprise_pct", "result",
    "move_1d_pct", "move_pct", "direction", "market_move_pct", "beta", "abnormal_pct",
    "pre_vol_pct", "move_sigma", "runup_20d_pct", "momentum_60d_pct", "market_20d_pct",
    "is_after_close",
]
HISTORY_COLUMNS = [
    "prior_beat_rate", "prior_avg_surprise", "last_surprise",
    "prior_avg_abs_move", "prior_up_rate", "n_prior",
]


# ---------- Small helpers ----------

def daily_returns(close: pd.Series) -> pd.Series:
    return close / close.shift(1) - 1


def timing_label(ts: pd.Timestamp) -> str:
    if ts.hour == 0 and ts.minute == 0:
        return "Time not listed"
    return "After close" if ts.hour >= AFTER_CLOSE_HOUR else "Before open"


def classify_result(estimate, actual) -> str:
    if pd.isna(estimate) or pd.isna(actual):
        return "n/a"
    difference = float(actual) - float(estimate)
    if abs(difference) < 0.005:
        return "Met"
    return "Beat" if difference > 0 else "Miss"


def surprise_value(estimate, actual, reported) -> float:
    if pd.notna(reported):
        return float(reported)
    if pd.notna(estimate) and pd.notna(actual) and float(estimate) != 0:
        return (float(actual) - float(estimate)) / abs(float(estimate)) * 100
    return float("nan")


def period_return(close: pd.Series | None, end_day: pd.Timestamp, days: int) -> float:
    """Return over `days` trading days ending on end_day (as a fraction)."""
    if close is None or close.empty:
        return float("nan")
    history = close.loc[:end_day]
    if len(history) <= days:
        return float("nan")
    return float(history.iloc[-1] / history.iloc[-1 - days] - 1)


def reaction_window(trading_days: pd.DatetimeIndex, ts: pd.Timestamp):
    """(pre_day, post_day): last close before the news, first close after it."""
    day = ts.normalize()
    pos = int(trading_days.searchsorted(day))
    is_trading_day = pos < len(trading_days) and trading_days[pos] == day
    if ts.hour >= AFTER_CLOSE_HOUR and is_trading_day:
        pre_pos, post_pos = pos, pos + 1
    else:
        pre_pos, post_pos = pos - 1, pos
    if pre_pos < 0 or post_pos >= len(trading_days):
        return None
    return trading_days[pre_pos], trading_days[post_pos]


def estimate_beta(stock_ret: pd.Series, market_ret: pd.Series, before: pd.Timestamp,
                  joined: pd.DataFrame | None = None) -> float:
    """How much the stock moves with the market, measured in the year before `before`.

    `joined` (stock and market returns side by side) can be passed in to save time.
    """
    if joined is None:
        joined = pd.concat([stock_ret, market_ret], axis=1, join="inner").dropna()
    joined = joined[joined.index < before]
    joined = joined.iloc[:-BETA_GAP] if len(joined) > BETA_GAP else joined.iloc[0:0]
    joined = joined.iloc[-BETA_WINDOW:]
    if len(joined) < MIN_BETA_DAYS:
        return 1.0
    y = joined.iloc[:, 0].to_numpy(dtype=float)
    x = joined.iloc[:, 1].to_numpy(dtype=float)
    variance = float(np.var(x))
    if variance <= 0:
        return 1.0
    return float(np.cov(y, x, ddof=0)[0, 1] / variance)


def current_volatility(prices: pd.DataFrame) -> float:
    if prices.empty:
        return float("nan")
    rets = daily_returns(prices["Close"]).dropna().iloc[-VOL_WINDOW:]
    if len(rets) < MIN_VOL_DAYS:
        return float("nan")
    return float(rets.std())


# ---------- Event table ----------

def compute_earnings_moves(
    prices: pd.DataFrame, market_prices: pd.DataFrame, earnings: pd.DataFrame
) -> pd.DataFrame:
    """One row per past earnings report, oldest first. Moves are in percent."""
    if prices.empty or earnings.empty:
        return pd.DataFrame(columns=MOVE_COLUMNS)

    close = prices["Close"]
    stock_ret = daily_returns(close)
    has_market = not market_prices.empty and "Close" in market_prices.columns
    market_close = market_prices["Close"] if has_market else None
    market_ret = daily_returns(market_close) if has_market else None
    joined = pd.concat([stock_ret, market_ret], axis=1, join="inner").dropna() if has_market else None

    rows = []
    for _, event in earnings.iterrows():
        ts = event["timestamp"]
        window = reaction_window(close.index, ts)
        if window is None:
            continue
        pre, post = window
        if (post - pre).days > MAX_WINDOW_DAYS:
            continue

        post_pos = int(close.index.get_loc(post))
        post2 = close.index[post_pos + 1] if post_pos + 1 < len(close) else None
        if post2 is not None and (post2 - post).days > MAX_WINDOW_DAYS:
            post2 = None

        history = stock_ret.loc[:pre].dropna().iloc[-VOL_WINDOW:]
        if len(history) < MIN_VOL_DAYS:
            continue
        pre_vol = float(history.std())
        if not np.isfinite(pre_vol) or pre_vol <= 0:
            continue

        move_1d = float(close[post] / close[pre] - 1)
        move_2d = float(close[post2] / close[pre] - 1) if post2 is not None else np.nan

        market_move = beta = abnormal = np.nan
        if has_market and post2 is not None and pre in market_close.index and post2 in market_close.index:
            market_move = float(market_close[post2] / market_close[pre] - 1)
            beta = estimate_beta(stock_ret, market_ret, pre, joined)
            abnormal = move_2d - beta * market_move

        if np.isnan(move_2d):
            direction = "Pending"
        else:
            direction = "Up" if move_2d > 0 else ("Down" if move_2d < 0 else "Flat")

        rows.append(
            {
                "date": ts.date(),
                "timing": timing_label(ts),
                "eps_estimate": event["eps_estimate"],
                "eps_actual": event["eps_actual"],
                "surprise_pct": surprise_value(event["eps_estimate"], event["eps_actual"], event["surprise_pct"]),
                "result": classify_result(event["eps_estimate"], event["eps_actual"]),
                "move_1d_pct": move_1d * 100,
                "move_pct": move_2d * 100,
                "direction": direction,
                "market_move_pct": market_move * 100,
                "beta": beta,
                "abnormal_pct": abnormal * 100,
                "pre_vol_pct": pre_vol * 100,
                "move_sigma": abs(move_2d) / (pre_vol * SQRT2),
                "runup_20d_pct": period_return(close, pre, 20) * 100,
                "momentum_60d_pct": period_return(close, pre, 60) * 100,
                "market_20d_pct": period_return(market_close, pre, 20) * 100,
                "is_after_close": 1.0 if ts.hour >= AFTER_CLOSE_HOUR else 0.0,
            }
        )

    if not rows:
        return pd.DataFrame(columns=MOVE_COLUMNS)
    return pd.DataFrame(rows, columns=MOVE_COLUMNS)


# ---------- Features known before each report ----------

def history_stats(past: pd.DataFrame) -> dict:
    """Summary of earlier reports (only data known before the next report)."""
    stats = {name: float("nan") for name in HISTORY_COLUMNS}
    stats["n_prior"] = float(len(past))
    if past.empty:
        return stats

    known = past["result"][past["result"].isin(RESULTS)].tail(HISTORY_EVENTS)
    if len(known) >= 2:
        stats["prior_beat_rate"] = float((known == "Beat").mean())

    surprises = pd.to_numeric(past["surprise_pct"], errors="coerce").dropna().clip(-100, 100)
    if len(surprises):
        stats["prior_avg_surprise"] = float(surprises.tail(4).mean())
        stats["last_surprise"] = float(surprises.iloc[-1])

    moves = pd.to_numeric(past["move_pct"], errors="coerce").dropna().tail(HISTORY_EVENTS)
    if len(moves) >= 2:
        stats["prior_avg_abs_move"] = float(moves.abs().mean())
        stats["prior_up_rate"] = float((moves > 0).mean())
    return stats


def add_history_features(moves: pd.DataFrame) -> pd.DataFrame:
    """Add the HISTORY_COLUMNS to every row, using only earlier rows."""
    moves = moves.reset_index(drop=True).copy()
    stats = [history_stats(moves.iloc[:i]) for i in range(len(moves))]
    history = pd.DataFrame(stats, columns=HISTORY_COLUMNS, index=moves.index)
    return pd.concat([moves, history], axis=1)


def upcoming_features(prices: pd.DataFrame, market_prices: pd.DataFrame, moves: pd.DataFrame,
                      next_ts: pd.Timestamp | None, sector: str) -> dict | None:
    """Features for the next (not yet reported) earnings, using data up to today.

    next_ts can be None when the date isn't announced yet.
    """
    if prices.empty:
        return None
    close = prices["Close"]
    last_day = close.index[-1]
    market_close = market_prices["Close"] if not market_prices.empty and "Close" in market_prices else None

    features = history_stats(moves)
    features.update(
        {
            "runup_20d_pct": period_return(close, last_day, 20) * 100,
            "momentum_60d_pct": period_return(close, last_day, 60) * 100,
            "market_20d_pct": period_return(market_close, last_day, 20) * 100,
            "pre_vol_pct": current_volatility(prices) * 100,
            "is_after_close": float("nan") if next_ts is None or timing_label(next_ts) == "Time not listed"
            else (1.0 if next_ts.hour >= AFTER_CLOSE_HOUR else 0.0),
            "sector": sector,
        }
    )
    return features


# ---------- Per-stock summaries and simple forecast ----------

def earnings_summary(moves: pd.DataFrame) -> dict:
    """Beat rate and how the stock reacted after beats vs. misses."""
    done = moves[moves["result"].isin(RESULTS) & moves["move_pct"].notna()]
    beats = done[done["result"] == "Beat"]
    misses = done[done["result"] == "Miss"]

    def up_rate(df):
        return float((df["move_pct"] > 0).mean() * 100) if len(df) else float("nan")

    def avg(df):
        return float(df["move_pct"].mean()) if len(df) else float("nan")

    return {
        "reports": int(len(done)),
        "beat_rate": float((done["result"] == "Beat").mean() * 100) if len(done) else float("nan"),
        "up_rate": up_rate(done),
        "avg_abs_move": float(done["move_pct"].abs().mean()) if len(done) else float("nan"),
        "beats": int(len(beats)),
        "misses": int(len(misses)),
        "up_after_beat": up_rate(beats),
        "up_after_miss": up_rate(misses),
        "avg_move_after_beat": avg(beats),
        "avg_move_after_miss": avg(misses),
    }


def expected_move(moves: pd.DataFrame, current_vol: float, lookback: int = 12) -> dict | None:
    """Forecast the size of the 2-day move after the next report (per-stock method)."""
    recent = moves.dropna(subset=["move_pct", "move_sigma"]).tail(lookback)
    if len(recent) < 4:
        return None

    abs_moves = recent["move_pct"].abs()
    sigmas = recent["move_sigma"]
    known = recent["result"][recent["result"].isin(RESULTS)]
    result = {
        "baseline": float(abs_moves.mean()),
        "n_events": int(len(recent)),
        "up_share": float((recent["move_pct"] > 0).mean() * 100),
        "beat_share": float((known == "Beat").mean() * 100) if len(known) else float("nan"),
        "largest": float(abs_moves.max()),
    }
    if np.isfinite(current_vol) and current_vol > 0:
        scale = current_vol * SQRT2 * 100
        result.update(
            expected=float(sigmas.mean() * scale),
            low=float(sigmas.quantile(0.25) * scale),
            high=float(sigmas.quantile(0.75) * scale),
            method="volatility-scaled",
        )
    else:
        result.update(
            expected=result["baseline"],
            low=float(abs_moves.quantile(0.25)),
            high=float(abs_moves.quantile(0.75)),
            method="historical average",
        )
    return result


def backtest(moves: pd.DataFrame, min_history: int = 4, lookback: int = 12):
    """Test the per-stock forecast on every past report using only earlier data."""
    data = moves.dropna(subset=["move_pct", "move_sigma", "pre_vol_pct"]).reset_index(drop=True)
    rows = []
    for i in range(min_history, len(data)):
        past = data.iloc[max(0, i - lookback):i]
        actual = abs(float(data.loc[i, "move_pct"]))
        baseline_pred = float(past["move_pct"].abs().mean())
        scaled_pred = float(past["move_sigma"].mean() * data.loc[i, "pre_vol_pct"] * SQRT2)
        rows.append(
            {
                "date": data.loc[i, "date"],
                "actual_move_pct": actual,
                "baseline_forecast_pct": baseline_pred,
                "model_forecast_pct": scaled_pred,
                "baseline_error_pct": abs(actual - baseline_pred),
                "model_error_pct": abs(actual - scaled_pred),
            }
        )
    if not rows:
        return None, None

    table = pd.DataFrame(rows)
    baseline_mae = float(table["baseline_error_pct"].mean())
    model_mae = float(table["model_error_pct"].mean())
    summary = {
        "tests": int(len(table)),
        "baseline_mae": baseline_mae,
        "model_mae": model_mae,
        "improvement_pct": float((baseline_mae - model_mae) / baseline_mae * 100) if baseline_mae > 0 else 0.0,
        "model_wins_pct": float((table["model_error_pct"] < table["baseline_error_pct"]).mean() * 100),
    }
    return table, summary
