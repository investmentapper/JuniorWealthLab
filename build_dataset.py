"""Collects ~10+ years of earnings history for every S&P 500 stock.

Output: data/earnings_dataset.csv.gz (one row per earnings report), which
train_model.py uses to train the prediction models.

Run:
    python build_dataset.py              # all ~500 stocks (about 20-40 minutes)
    python build_dataset.py --limit 20   # quick test with the first 20 stocks
    python build_dataset.py AAPL MSFT    # only these stocks
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

from data import get_earnings_dates, get_prices
from model import add_history_features, compute_earnings_moves
from sp500 import load_sp500

OUTPUT_PATH = Path(__file__).parent / "data" / "earnings_dataset.csv.gz"
PAUSE_SECONDS = 0.5      # be polite to Yahoo so it doesn't block us
RETRIES = 2


def fetch_with_retry(func, *args):
    for attempt in range(RETRIES):
        result = func(*args)
        if result is not None and not result.empty:
            return result
        time.sleep(attempt + 1)
    return result


def build_one(symbol: str, sector: str, market: pd.DataFrame) -> pd.DataFrame:
    prices = fetch_with_retry(get_prices, symbol, "max")
    if prices.empty:
        return pd.DataFrame()
    earnings = fetch_with_retry(get_earnings_dates, symbol, 64)
    if earnings.empty:
        return pd.DataFrame()

    moves = compute_earnings_moves(prices, market, earnings)
    if moves.empty:
        return pd.DataFrame()
    moves = add_history_features(moves)
    moves.insert(0, "symbol", symbol)
    moves.insert(1, "sector", sector)
    return moves


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect S&P 500 earnings history.")
    parser.add_argument("symbols", nargs="*", help="only these symbols (default: all)")
    parser.add_argument("--limit", type=int, default=None, help="only the first N stocks")
    options = parser.parse_args()

    companies = load_sp500()
    if options.symbols:
        wanted = {s.upper() for s in options.symbols}
        companies = companies[companies["symbol"].isin(wanted)]
    if options.limit:
        companies = companies.head(options.limit)

    print(f"Collecting earnings history for {len(companies)} stocks...")
    market = fetch_with_retry(get_prices, "SPY", "max")
    if market.empty:
        print("Could not download SPY (market) prices. Check your internet connection and try again.")
        return 1

    frames, failed = [], []
    start = time.time()
    for i, row in enumerate(companies.itertuples(index=False), start=1):
        try:
            frame = build_one(row.symbol, row.sector, market)
        except Exception as error:  # keep going if one stock fails
            print(f"  {row.symbol}: error ({error})")
            frame = pd.DataFrame()
        if frame.empty:
            failed.append(row.symbol)
        else:
            frames.append(frame)
        if i % 25 == 0 or i == len(companies):
            minutes = (time.time() - start) / 60
            print(f"  {i}/{len(companies)} done ({minutes:.1f} min), {len(failed)} without data")
        time.sleep(PAUSE_SECONDS)

    if not frames:
        print("No data collected. Yahoo may be blocking requests; wait a while and try again.")
        return 1

    dataset = pd.concat(frames, ignore_index=True)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(OUTPUT_PATH, index=False, compression="gzip")
    print(f"\nSaved {len(dataset):,} earnings reports from {dataset['symbol'].nunique()} stocks to {OUTPUT_PATH}")
    if failed:
        print(f"No data for {len(failed)} stocks: {', '.join(failed[:30])}{' ...' if len(failed) > 30 else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
