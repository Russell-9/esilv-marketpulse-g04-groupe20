"""One data interface for the whole app: get_prices(ticker).

Order: fresh cache -> Yahoo Finance (live) -> Bloomberg approved sample -> local CSV.
The first source that works wins, and its result is saved in the cache.
"""

import csv
import json
import time
from pathlib import Path

from providers.bloomberg_provider import fetch_bloomberg_prices
from providers.yahoo_provider import YAHOO_SYMBOLS, fetch_yahoo_prices

CACHE_DIR = Path("data/cache")
CACHE_MAX_AGE_SECONDS = 15 * 60  # 15 minutes
SAMPLE_CSV = Path("data/sample/prices.csv")


# ---- cache ----


def cache_path(ticker, cache_dir=CACHE_DIR):
    """File where the cached prices of one ticker are stored."""
    return Path(cache_dir) / f"{ticker}.json"


def load_cache(ticker, cache_dir=CACHE_DIR, max_age=CACHE_MAX_AGE_SECONDS):
    """Return the cached payload if it exists and is fresh enough, else None."""
    path = cache_path(ticker, cache_dir)
    if not path.exists():
        return None
    if time.time() - path.stat().st_mtime > max_age:
        return None  # too old: fetch again
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def save_cache(ticker, payload, cache_dir=CACHE_DIR):
    """Write the prices and the name of the source that produced them."""
    path = cache_path(ticker, cache_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(payload, file)


# ---- sources ----


def from_bloomberg(ticker):
    """Bloomberg stage (APPROVED_SAMPLE): only knows the tickers of the sample."""
    return fetch_bloomberg_prices(ticker)


def from_yahoo(ticker):
    """Yahoo Finance live data, last month, daily; needs internet."""
    return fetch_yahoo_prices(YAHOO_SYMBOLS.get(ticker, ticker), ticker)


def from_sample_csv(ticker, path=SAMPLE_CSV):
    """Last-resort offline source: the rows of data/sample/prices.csv."""
    with open(path, encoding="utf-8") as file:
        rows = [
            {
                "date": row["date"],
                "ticker": row["ticker"],
                "open": float(row["open"]),
                "high": float(row["high"]),
                "low": float(row["low"]),
                "close": float(row["close"]),
                "volume": int(row["volume"]),
            }
            for row in csv.DictReader(file)
            if row["ticker"] == ticker
        ]
    if not rows:
        raise ValueError(f"No sample data for {ticker}")
    return rows


SOURCES = [
    ("yahoo", from_yahoo),
    ("bloomberg", from_bloomberg),
    ("sample_csv", from_sample_csv),
]


# ---- public interface ----


def get_prices(ticker, sources=SOURCES, cache_dir=CACHE_DIR):
    """Return (prices, source_name). Raise RuntimeError if every source fails."""
    cached = load_cache(ticker, cache_dir)
    if cached is not None:
        return cached["prices"], f"{cached['source']} (cache)"

    errors = []
    for name, fetch in sources:
        try:
            prices = fetch(ticker)
        except Exception as error:  # a broken source must never crash the app
            errors.append(f"{name}: {error}")
            continue
        if prices:
            save_cache(ticker, {"source": name, "prices": prices}, cache_dir)
            return prices, name
        errors.append(f"{name}: no data")

    raise RuntimeError(f"All data sources failed for {ticker}: {errors}")
