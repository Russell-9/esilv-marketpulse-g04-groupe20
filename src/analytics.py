def index_by_date(prices):
    return {row["date"]: row for row in prices}


def align_series(instrument_prices, benchmark_prices):
    instrument_by_date = index_by_date(instrument_prices)
    benchmark_by_date = index_by_date(benchmark_prices)

    common_dates = sorted(set(instrument_by_date) & set(benchmark_by_date))

    aligned_instrument = [instrument_by_date[date] for date in common_dates]

    aligned_benchmark = [benchmark_by_date[date] for date in common_dates]

    return aligned_instrument, aligned_benchmark


def calculate_period_return(prices):
    if not prices:
        raise ValueError("prices must not be empty")

    first_close = prices[0]["close"]
    last_close = prices[-1]["close"]

    return (last_close / first_close - 1) * 100


def calculate_relative_performance(instrument_return, benchmark_return):
    return instrument_return - benchmark_return


def calculate_base_100(prices):
    first_close = prices[0]["close"]
    result = []

    for row in prices:
        result.append(
            {
                "date": row["date"],
                "ticker": row["ticker"],
                "value": row["close"] / first_close * 100,
            }
        )

    return result


def calculate_daily_returns(prices):
    returns = []

    for index in range(1, len(prices)):
        previous = prices[index - 1]
        current = prices[index]
        returns.append(
            {
                "date": current["date"],
                "ticker": current["ticker"],
                "return": (current["close"] / previous["close"] - 1) * 100,
            }
        )

    return returns




def calculate_volatility(prices, periods_per_year=252):
    returns = [row["return"] for row in calculate_daily_returns(prices)]
    if len(returns) < 2:
        raise ValueError("need at least 3 prices to compute volatility")

    mean = sum(returns) / len(returns)
    variance = sum((r - mean) ** 2 for r in returns) / (len(returns) - 1)

    return variance**0.5 * periods_per_year**0.5


def calculate_max_drawdown(prices):
    if not prices:
        raise ValueError("prices must not be empty")

    peak = prices[0]["close"]
    worst = 0.0

    for row in prices:
        peak = max(peak, row["close"])
        drawdown = (row["close"] / peak - 1) * 100
        worst = min(worst, drawdown)

    return worst