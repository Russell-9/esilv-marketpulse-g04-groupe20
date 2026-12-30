import pytest

from data_layer import from_sample_csv, get_prices

PRICES = [{"date": "2026-09-01", "ticker": "AAPL", "close": 100.0}]


def broken_source(ticker):
    raise ConnectionError("source is down")


def working_source(ticker):
    return PRICES


def test_uses_first_source_that_works(tmp_path):
    prices, source = get_prices("AAPL", [("ok", working_source)], cache_dir=tmp_path)
    assert prices == PRICES
    assert source == "ok"


def test_falls_back_when_first_source_fails(tmp_path):
    sources = [("bloomberg", broken_source), ("yahoo", working_source)]
    prices, source = get_prices("AAPL", sources, cache_dir=tmp_path)
    assert prices == PRICES
    assert source == "yahoo"


def test_second_call_comes_from_cache(tmp_path):
    get_prices("AAPL", [("yahoo", working_source)], cache_dir=tmp_path)
    # even if every source is now down, the cache answers
    prices, source = get_prices("AAPL", [("yahoo", broken_source)], cache_dir=tmp_path)
    assert prices == PRICES
    assert source == "yahoo (cache)"


def test_raises_when_every_source_fails(tmp_path):
    with pytest.raises(RuntimeError):
        get_prices("AAPL", [("a", broken_source), ("b", broken_source)], cache_dir=tmp_path)


def test_sample_csv_fallback_reads_the_right_ticker():
    prices = from_sample_csv("SP500")
    assert len(prices) == 21
    assert {row["ticker"] for row in prices} == {"SP500"}
