import requests

def test_open_er_api_usd_smoke():
    url = "https://open.er-api.com/v6/latest/USD"
    r = requests.get(url, timeout=15)
    assert r.status_code == 200
    js = r.json()
    assert "rates" in js
