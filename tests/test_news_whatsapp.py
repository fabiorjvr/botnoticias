import os
from dotenv import load_dotenv
from scripts.news_clients import fetch_newsdata, fetch_gnews_top, fetch_gnews_search
from scripts.whatsapp_format import render_chat

load_dotenv()

def test_brasil_economia_whatsapp():
    br_nd = fetch_newsdata(country="br", category="business", language="pt", max_results=5, max_age_hours=24)
    br_gn = fetch_gnews_top(country="br", category="business", language="pt", max_results=5, max_age_hours=24)
    txt_nd = render_chat("NewsData.io", "Brasil", "Economia (24h)", br_nd)
    txt_gn = render_chat("GNews.io", "Brasil", "Economia (24h)", br_gn)
    print("\n" + txt_nd + "\n")
    print(txt_gn + "\n")
    assert len(br_nd) >= 0 and len(br_nd) <= 5
    assert len(br_gn) >= 0 and len(br_gn) <= 5

def test_usa_economia_whatsapp():
    us_nd = fetch_newsdata(country="us", category="business", language="en", max_results=5, max_age_hours=24)
    us_gn = fetch_gnews_top(country="us", category="business", language="en", max_results=5, max_age_hours=24)
    txt_nd = render_chat("NewsData.io", "EUA", "Economia (24h)", us_nd)
    txt_gn = render_chat("GNews.io", "EUA", "Economia (24h)", us_gn)
    print("\n" + txt_nd + "\n")
    print(txt_gn + "\n")
    assert len(us_nd) >= 0 and len(us_nd) <= 5
    assert len(us_gn) >= 0 and len(us_gn) <= 5

def test_ai_whatsapp():
    ai_nd = fetch_newsdata(country="us", category="technology", language="en", max_results=5, max_age_hours=5*24)
    ai_gn = fetch_gnews_search(query="artificial intelligence", language="en", max_results=5, max_age_days=5)
    txt_nd = render_chat("NewsData.io", "Global", "Inteligência Artificial (5 dias)", ai_nd)
    txt_gn = render_chat("GNews.io", "Global", "Inteligência Artificial (5 dias)", ai_gn)
    print("\n" + txt_nd + "\n")
    print(txt_gn + "\n")
    assert len(ai_nd) >= 0 and len(ai_nd) <= 5
    assert len(ai_gn) >= 0 and len(ai_gn) <= 5
