import os
import requests
import pytest
from dotenv import load_dotenv

load_dotenv()

def test_newsdata_brasil_smoke():
    key = os.getenv("NEWSDATA_API_KEY")
    assert key
    url = "https://newsdata.io/api/1/news"
    params = {"apikey": key, "country": "br", "category": "business", "language": "pt"}
    r = requests.get(url, params=params, timeout=15)
    assert r.status_code == 200
    js = r.json()
    assert "results" in js

def test_gnews_brasil_smoke():
    token = os.getenv("GNEWS_API_KEY")
    if not token:
        pytest.skip("GNEWS_API_KEY ausente")
    url = "https://gnews.io/api/v4/top-headlines"
    params = {"token": token, "country": "br", "category": "business", "lang": "pt", "max": 3}
    r = requests.get(url, params=params, timeout=15)
    assert r.status_code == 200
    js = r.json()
    assert "articles" in js
