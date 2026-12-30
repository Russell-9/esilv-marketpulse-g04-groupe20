from datetime import datetime

import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from main import INSTRUMENTS, build_market_snapshot

REFRESH_SECONDS = 60

app = Dash(__name__)
app.title = "MarketPulse"

app.layout = html.Div(
    [
        html.H1("MarketPulse"),
        html.Label("Instrument"),
        dcc.Dropdown(
            id="instrument",
            options=[
                {"label": f"{ticker} - {name}", "value": ticker}
                for ticker, name in INSTRUMENTS.items()
            ],
            value="AAPL",
            clearable=False,
            style={"width": "320px"},
        ),
        # fires every REFRESH_SECONDS: the callback below runs again
        dcc.Interval(id="refresh", interval=REFRESH_SECONDS * 1000),
        html.Div(id="content"),
    ]
)


def indicator(title, text):
    """One metric block: a title and its value."""
    return html.Div([html.H3(title), html.P(text)])


def build_figure(snapshot):
    """Base 100 chart of the instrument and the benchmark."""
    figure = go.Figure()
    for key, meta in (
        ("instrument_base_100", snapshot["instrument"]),
        ("benchmark_base_100", snapshot["benchmark"]),
    ):
        series = snapshot[key]
        figure.add_trace(
            go.Scatter(
                x=[row["date"] for row in series],
                y=[row["value"] for row in series],
                mode="lines",
                name=meta["ticker"],
            )
        )
    figure.update_layout(
        title="Instrument vs Benchmark - Base 100",
        xaxis_title="Date",
        yaxis_title="Base 100",
    )
    return figure


def render(snapshot):
    """Turn a snapshot into the page content (context, performance, risk, chart)."""
    instrument = snapshot["instrument"]
    benchmark = snapshot["benchmark"]
    i_ticker = instrument["ticker"]
    b_ticker = benchmark["ticker"]
    return [
        html.P(f"Data source: {snapshot['provider']}"),
        html.P(f"Benchmark: {b_ticker} - {benchmark['name']}"),
        html.P(f"Lookback: {snapshot['lookback']} | Interval: {snapshot['interval']}"),
        html.P(f"Last update: {datetime.now():%H:%M:%S} (every {REFRESH_SECONDS}s)"),
        html.H2("Performance"),
        indicator("Instrument Return", f"{snapshot['instrument_return']:+.2f}%"),
        indicator("Benchmark Return", f"{snapshot['benchmark_return']:+.2f}%"),
        indicator("Relative Performance", f"{snapshot['relative_performance']:+.2f} pts"),
        html.H2("Risk"),
        indicator(
            "Annualised Volatility",
            f"{i_ticker}: {snapshot['instrument_volatility']:.2f}% | "
            f"{b_ticker}: {snapshot['benchmark_volatility']:.2f}%",
        ),
        indicator(
            "Max Drawdown",
            f"{i_ticker}: {snapshot['instrument_max_drawdown']:.2f}% | "
            f"{b_ticker}: {snapshot['benchmark_max_drawdown']:.2f}%",
        ),
        dcc.Graph(figure=build_figure(snapshot)),
    ]


@app.callback(
    Output("content", "children"),
    Input("instrument", "value"),
    Input("refresh", "n_intervals"),
)
def update(instrument_ticker, _n_intervals):
    """Rebuild the page when the dropdown changes or the interval fires."""
    try:
        snapshot = build_market_snapshot(instrument_ticker)
    except Exception as error:  # never crash the page: show the problem instead
        return html.P(f"Data unavailable for {instrument_ticker}: {error}", style={"color": "red"})
    return render(snapshot)


if __name__ == "__main__":
    app.run(debug=False)
