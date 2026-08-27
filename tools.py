import os
import requests


def _get_quote(symbol: str) -> dict:
    api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
    response = requests.get(
        "https://www.alphavantage.co/query",
        params={
            "function": "GLOBAL_QUOTE",
            "symbol": symbol,
            "apikey": api_key,
        },
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()
    quote = data.get("Global Quote")
    if not quote:
        return {"error": f"No quote found for {symbol}"}
    return quote


def get_stock_price(symbol: str):
    quote = _get_quote(symbol)
    if "error" in quote:
        return quote
    return {
        "symbol": quote.get("01. symbol"),
        "price": float(quote.get("05. price")),
    }


def get_stock_change(symbol: str):
    quote = _get_quote(symbol)
    if "error" in quote:
        return quote
    return {
        "symbol": quote.get("01. symbol"),
        "change": quote.get("09. change"),
        "change_percent": quote.get("10. change percent"),
    }

def search_symbol(query: str):
    api_key = os.getenv('ALPHA_VANTAGE_API_KEY')
    url = "https://www.alphavantage.co/query"
    params = {
        "function": "SYMBOL_SEARCH",
        "keywords": query,
        "apikey": api_key
    }
    
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    matches = data.get("bestMatches", [])

    results = []
    for match in matches[:5]:
        results.append({
            "symbol": match.get("1. symbol"),
            "name": match.get("2. name"),
            "type": match.get("3. type"),
            "region": match.get("4. region"),
            "currency": match.get("8. currency"),
        })

    return results

def search_stock_news(symbol: str):
    """
    Search for recent news articles related to a stock.

    Args:
        symbol: Stock ticker symbol, e.g. AAPL or RELIANCE.BSE.

    Returns:
        A list of recent news articles containing
        title, summary, source, and publication time.
    """


    mock_news = {
        "AAPL": [
            {
                "title": "Apple reports strong quarterly iPhone demand",
                "summary": (
                    "Apple reported stronger-than-expected demand "
                    "for its latest iPhone lineup."
                ),
                "source": "Mock Financial News",
                "published": "2026-08-21T09:30:00Z",
            },
            {
                "title": "Analysts maintain positive outlook on Apple",
                "summary": (
                    "Several analysts maintained positive views "
                    "on Apple's future earnings growth."
                ),
                "source": "Mock Market News",
                "published": "2026-08-21T07:15:00Z",
            },
        ],

        "MSFT": [
            {
                "title": "Microsoft expands AI infrastructure investment",
                "summary": (
                    "Microsoft announced additional investment "
                    "in AI infrastructure and cloud capacity."
                ),
                "source": "Mock Financial News",
                "published": "2026-08-21T10:00:00Z",
            }
        ],

        "RELIANCE.BSE": [
            {
                "title": "Reliance announces new business expansion",
                "summary": (
                    "Reliance announced plans to expand investment "
                    "across several business segments."
                ),
                "source": "Mock Indian Market News",
                "published": "2026-08-21T08:45:00Z",
            }
        ],
    }

    symbol = symbol.upper()

    return mock_news.get(
        symbol,
        []
    )