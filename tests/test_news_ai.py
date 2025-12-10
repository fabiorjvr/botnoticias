import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_newsdata_ai_query_smoke():
    key = os.getenv("NEWSDATA_API_KEY")
    assert key
    url = "https://newsdata.io/api/1/news"
    params = {"apikey": key, "q": "artificial intelligence", "language": "en"}
    r = requests.get(url, params=params, timeout=15)
    assert r.status_code == 200
    js = r.json()
    assert "results" in js
