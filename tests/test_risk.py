import pytest

from analytics import calculate_max_drawdown, calculate_volatility


def make_prices(closes):
    return [
        {"date": f"2026-09-{day:02d}", "ticker": "AAPL", "close": close}
        for day, close in enumerate(closes, start=1)
    ]


def test_max_drawdown_known_values():
    # peak 120, then trough 90 -> (90 / 120 - 1) * 100 = -25
    prices = make_prices([100.0, 120.0, 90.0, 110.0])
    assert calculate_max_drawdown(prices) == pytest.approx(-25.0)


def test_max_drawdown_is_zero_when_prices_only_rise():
    prices = make_prices([100.0, 101.0, 105.0])
    assert calculate_max_drawdown(prices) == 0.0


def test_volatility_is_zero_for_constant_returns():
    # +10% every day -> returns never move -> volatility 0
    prices = make_prices([100.0, 110.0, 121.0])
    assert calculate_volatility(prices) == pytest.approx(0.0)


def test_volatility_known_value():
    # daily returns: +10% and -10% -> stdev = 14.142...; x sqrt(252)
    prices = make_prices([100.0, 110.0, 99.0])
    assert calculate_volatility(prices) == pytest.approx(200**0.5 * 252**0.5)


def test_risk_rejects_too_few_prices():
    with pytest.raises(ValueError):
        calculate_max_drawdown([])
    with pytest.raises(ValueError):
        calculate_volatility(make_prices([100.0, 101.0]))