import requests

def test_coingecko_markets_smoke():
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {"vs_currency": "usd", "order": "market_cap_desc", "per_page": 5, "page": 1, "sparkline": "false"}
    r = requests.get(url, params=params, timeout=15)
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
