from analytics import (
    align_series,
    calculate_base_100,
    calculate_max_drawdown,
    calculate_period_return,
    calculate_relative_performance,
    calculate_volatility,
)
from data_layer import get_prices

# Instruments the user can pick in the dashboard
INSTRUMENTS = {
    "AAPL": "Apple Inc.",
    "MSFT": "Microsoft Corp.",
    "NVDA": "NVIDIA Corp.",
}
BENCHMARK = {"ticker": "SP500", "name": "S&P 500"}

LOOKBACK_LABEL = "1 month"
INTERVAL_LABEL = "Daily"


def build_market_snapshot(instrument_ticker="AAPL"):
    """Fetch, align and analyse one instrument vs the benchmark."""
    if instrument_ticker not in INSTRUMENTS:
        raise ValueError(f"Unknown instrument: {instrument_ticker}")

    instrument = {"ticker": instrument_ticker, "name": INSTRUMENTS[instrument_ticker]}
    benchmark = BENCHMARK

    # one data interface: the app never knows which provider answered
    instrument_prices, instrument_source = get_prices(instrument["ticker"])
    benchmark_prices, benchmark_source = get_prices(benchmark["ticker"])

    aligned_instrument, aligned_benchmark = align_series(
        instrument_prices,
        benchmark_prices,
    )

    if len(aligned_instrument) < 3:
        raise ValueError("Not enough common dates between instrument and benchmark")

    instrument_return = calculate_period_return(aligned_instrument)
    benchmark_return = calculate_period_return(aligned_benchmark)

    return {
        "provider": f"{instrument['ticker']}: {instrument_source} | "
        f"{benchmark['ticker']}: {benchmark_source}",
        "lookback": LOOKBACK_LABEL,
        "interval": INTERVAL_LABEL,
        "instrument": instrument,
        "benchmark": benchmark,
        "instrument_return": instrument_return,
        "benchmark_return": benchmark_return,
        "relative_performance": calculate_relative_performance(
            instrument_return,
            benchmark_return,
        ),
        "instrument_base_100": calculate_base_100(aligned_instrument),
        "benchmark_base_100": calculate_base_100(aligned_benchmark),
        "instrument_volatility": calculate_volatility(aligned_instrument),
        "benchmark_volatility": calculate_volatility(aligned_benchmark),
        "instrument_max_drawdown": calculate_max_drawdown(aligned_instrument),
        "benchmark_max_drawdown": calculate_max_drawdown(aligned_benchmark),
    }


def main():
    """Terminal version of the market monitor."""
    snapshot = build_market_snapshot()

    instrument = snapshot["instrument"]
    benchmark = snapshot["benchmark"]
    instrument_base_100 = snapshot["instrument_base_100"]

    print("=== MarketPulse ===")
    print(f"Data source : {snapshot['provider']}")
    print(f"Instrument  : {instrument['ticker']} - {instrument['name']}")
    print(f"Benchmark   : {benchmark['ticker']} - {benchmark['name']}")
    print(f"First date  : {instrument_base_100[0]['date']}")
    print(f"Last date   : {instrument_base_100[-1]['date']}")
    print(f"Instrument return    : {snapshot['instrument_return']:+.2f}%")
    print(f"Benchmark return     : {snapshot['benchmark_return']:+.2f}%")
    print(f"Relative performance : {snapshot['relative_performance']:+.2f} pts")
    print(f"Volatility           : {snapshot['instrument_volatility']:.2f}%")
    print(f"Max drawdown         : {snapshot['instrument_max_drawdown']:.2f}%")


if __name__ == "__main__":
    main()
