"""The list of S&P 500 companies.

Tries to download the latest list from Wikipedia. If that fails, it uses the
copy saved in data/sp500.csv (so the site always works).
"""

from __future__ import annotations

from io import StringIO
from pathlib import Path

import pandas as pd
import requests

from storage import TICKER_PATTERN

LOCAL_PATH = Path(__file__).parent / "data" / "sp500.csv"
WIKIPEDIA_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
COLUMNS = ["symbol", "name", "sector", "industry"]


def _from_wikipedia() -> pd.DataFrame:
    response = requests.get(WIKIPEDIA_URL, headers={"User-Agent": "Mozilla/5.0 (stock research app)"}, timeout=15)
    response.raise_for_status()
    for table in pd.read_html(StringIO(response.text)):
        if {"Symbol", "Security", "GICS Sector"}.issubset(table.columns):
            out = pd.DataFrame(
                {
                    "symbol": table["Symbol"].astype(str).str.strip(),
                    "name": table["Security"].astype(str).str.strip(),
                    "sector": table["GICS Sector"].astype(str).str.strip(),
                    "industry": table["GICS Sub-Industry"].astype(str).str.strip()
                    if "GICS Sub-Industry" in table.columns else "",
                }
            )
            if 450 <= len(out) <= 600:
                return out
    raise ValueError("S&P 500 table not found")


def load_sp500(try_online: bool = True) -> pd.DataFrame:
    """Columns: symbol (e.g. BRK.B), name, sector, industry. Sorted by symbol."""
    df = None
    if try_online:
        try:
            df = _from_wikipedia()
        except Exception:
            df = None
    if df is None:
        df = pd.read_csv(LOCAL_PATH)
    df = df.reindex(columns=COLUMNS).fillna("").astype(str)
    df["symbol"] = df["symbol"].str.strip().str.upper()
    # Only keep normal ticker symbols (guards against bad data from the web page).
    df = df[df["symbol"].map(lambda s: bool(TICKER_PATTERN.match(s)))]
    df = df.drop_duplicates("symbol").sort_values("symbol")
    return df.reset_index(drop=True)
