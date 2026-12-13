import math
import os

import requests

API_URL = "https://www.alphavantage.co/query"
USD_TO_INR = 83.50


class StockDataError(Exception):
    def __init__(self, message, status=503):
        super().__init__(message)
        self.status = status


def _fetch(function, symbol, **extra):
    key = os.getenv("ALPHA_VANTAGE_API_KEY", "").strip()
    if not key:
        raise StockDataError(
            "Stock data is not configured. Set ALPHA_VANTAGE_API_KEY and restart the app."
        )

    try:
        response = requests.get(
            API_URL,
            params={"function": function, "symbol": symbol, "apikey": key, **extra},
            timeout=10,
        )
        if response.status_code == 429:
            raise StockDataError("Stock data request limit reached. Try again later.", 429)
        if response.status_code in (401, 403):
            raise StockDataError("Alpha Vantage rejected the request. Check the configured key and plan.")
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError):
        # Request errors can contain the URL, including the API key.
        raise StockDataError("Stock data service is unavailable. Try again later.", 502) from None

    if not isinstance(data, dict):
        raise StockDataError("Stock data service returned an unexpected response.", 502)

    info = str(data.get("Information", "")).lower()
    if "Note" in data or any(word in info for word in
                             ("rate limit", "requests per", "call frequency")):
        raise StockDataError("Stock data request limit reached. Try again later.", 429)
    if "Information" in data:
        raise StockDataError("Alpha Vantage declined the request. Check the configured key and plan.")
    return data


def _price(value):
    price = float(value)
    if not math.isfinite(price):
        raise ValueError("Invalid price")
    return price


def get_stock_quote(symbol):
    data = _fetch("GLOBAL_QUOTE", symbol)
    quote = data.get("Global Quote")
    if not isinstance(quote, dict) or not quote.get("05. price"):
        return None
    try:
        price_usd = _price(quote["05. price"])
    except (TypeError, ValueError, OverflowError):
        raise StockDataError("Stock data service returned an invalid price.", 502) from None
    price_inr = price_usd * USD_TO_INR

    return {
        "symbol": symbol.upper(),
        "price_usd": round(price_usd, 2),
        "price_inr": round(price_inr, 2),
        "currency": "USD",
    }


def get_daily_graph_data(symbol):
    data = _fetch("TIME_SERIES_DAILY", symbol, outputsize="compact")
    series = data.get("Time Series (Daily)")
    if not isinstance(series, dict) or not series:
        return None
    dates = sorted(series)
    try:
        prices = [_price(series[date]["4. close"]) for date in dates]
    except (KeyError, TypeError, ValueError, OverflowError):
        raise StockDataError("Stock data service returned invalid graph data.", 502) from None
    return {"dates": dates, "prices": prices}
