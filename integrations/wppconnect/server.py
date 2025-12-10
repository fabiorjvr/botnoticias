import os
import sys
import json
from flask import Flask, request, jsonify
from dotenv import load_dotenv
import requests
root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if root not in sys.path:
    sys.path.append(root)
from scripts.news_clients import fetch_newsdata, fetch_gnews_top, fetch_gnews_search, fetch_apitube
from scripts.whatsapp_format import render_chat, render_api_group

load_dotenv()

app = Flask(__name__)

BASE_URL = os.getenv("WPP_BASE_URL", "http://localhost:21465")
SESSION = os.getenv("WPP_SESSION", "atlas-news")
TOKEN = os.getenv("WPP_API_TOKEN", "")
MENTION_PHONE = os.getenv("WPP_MENTION_PHONE", "")

def _send_text(chat_id: str, text: str) -> dict:
    url = f"{BASE_URL}/api/{SESSION}/sendText"
    headers = {"Content-Type": "application/json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    payload = {"chatId": chat_id, "text": text}
    r = requests.post(url, headers=headers, data=json.dumps(payload), timeout=15)
    return {"status_code": r.status_code, "body": r.text}

def _build_messages() -> list:
    kw_br = ["simples nacional","bradesco","dolar","selic","imposto","pib","agro","lucro real","lucro presumido","receitas","lucro liquido"]
    kw_us = ["elon musk","trump","tesla","fed","tax"]
    kw_ai = ["gemini","grok","chatgpt","deepseek","kimi","nano banana"]
    br_nd = fetch_newsdata("br","business","pt",5,24,kw_br)
    br_gn = fetch_gnews_top("br","business","pt",5,24,kw_br)
    us_nd = fetch_newsdata("us","business","en",5,24,kw_us)
    us_gn = fetch_gnews_top("us","business","en",5,24,kw_us)
    ai_nd = fetch_newsdata("us","technology","en",5,5*24,kw_ai)
    ai_gn = fetch_gnews_search("artificial intelligence","en",5,5,kw_ai)

    nd_block = render_api_group(
        "Noticias NewsData.io",
        [
            {"title": "*NewsData.io* • Brasil • Economia (24h)", "items": br_nd.get("items", [])},
            {"title": "*NewsData.io* • EUA • Economia (24h)", "items": us_nd.get("items", [])},
            {"title": "*NewsData.io* • Global • Inteligência Artificial (5 dias)", "items": ai_nd.get("items", [])},
        ]
    )
    gn_block = render_api_group(
        "Noticias GNews.io",
        [
            {"title": "*GNews.io* • Brasil • Economia (24h)", "items": br_gn.get("items", [])},
            {"title": "*GNews.io* • EUA • Economia (24h)", "items": us_gn.get("items", [])},
            {"title": "*GNews.io* • Global • Inteligência Artificial (5 dias)", "items": ai_gn.get("items", [])},
        ]
    )
    # APITube como terceira fonte (se disponível)
    ap_br = fetch_apitube("business", "br", "pt", 5, 24, kw_br)
    ap_us = fetch_apitube("business", "us", "en", 5, 24, kw_us)
    ap_ai = fetch_apitube("technology", "us", "en", 5, 5*24, kw_ai)
    ap_block = render_api_group(
        "Noticias APITube.io",
        [
            {"title": "*APITube* • Brasil • Economia (24h)", "items": ap_br.get("items", [])},
            {"title": "*APITube* • EUA • Economia (24h)", "items": ap_us.get("items", [])},
            {"title": "*APITube* • Global • Inteligência Artificial (5 dias)", "items": ap_ai.get("items", [])},
        ]
    )
    return [nd_block, gn_block, ap_block]

def _compile_digest() -> dict:
    kw_br = ["simples nacional","bradesco","dolar","selic","imposto","pib","agro","lucro real","lucro presumido","receitas","lucro liquido"]
    kw_us = ["elon musk","trump","tesla","fed","tax"]
    kw_ai = ["gemini","grok","chatgpt","deepseek","kimi","nano banana"]
    br_nd = fetch_newsdata("br","business","pt",5,24,kw_br)
    us_nd = fetch_newsdata("us","business","en",5,24,kw_us)
    ai_nd = fetch_newsdata("us","technology","en",5,5*24,kw_ai)
    br_gn = fetch_gnews_top("br","business","pt",5,24,kw_br, sites=["valor.globo.com","estadao.com.br","infomoney.com.br","investing.com"])
    us_gn = fetch_gnews_top("us","business","en",5,24,kw_us)
    ai_gn = fetch_gnews_search("artificial intelligence","en",5,5,kw_ai)
    ap_br = fetch_apitube("business","br","pt",5,24,kw_br)
    ap_us = fetch_apitube("business","us","en",5,24,kw_us)
    ap_ai = fetch_apitube("technology","us","en",5,5*24,kw_ai)
    return {
        "apis": [
            {"name": "NewsData.io", "sections": [{"title": "Brasil • Economia (24h)", "items": br_nd.get("items", [])}, {"title": "EUA • Economia (24h)", "items": us_nd.get("items", [])}, {"title": "Global • IA (5 dias)", "items": ai_nd.get("items", [])}]},
            {"name": "GNews.io", "sections": [{"title": "Brasil • Economia (24h)", "items": br_gn.get("items", [])}, {"title": "EUA • Economia (24h)", "items": us_gn.get("items", [])}, {"title": "Global • IA (5 dias)", "items": ai_gn.get("items", [])}]},
            {"name": "APITube.io", "sections": [{"title": "Brasil • Economia (24h)", "items": ap_br.get("items", [])}, {"title": "EUA • Economia (24h)", "items": ap_us.get("items", [])}, {"title": "Global • IA (5 dias)", "items": ap_ai.get("items", [])}]}
        ]
    }

@app.post("/webhook")
def webhook():
    data = request.get_json(force=True, silent=True) or {}
    body = json.dumps(data)[:1000]
    chat_id = data.get("chatId") or data.get("data", {}).get("chatId") or ""
    text = data.get("text") or data.get("body") or data.get("data", {}).get("body") or ""
    mention_list = data.get("mentionedJidList") or data.get("data", {}).get("mentionedJidList") or []
    hit = False
    if text and "atualiza ai" in text.lower():
        hit = True
    if MENTION_PHONE:
        digits = ''.join([c for c in MENTION_PHONE if c.isdigit()])
        if any(digits in (m or "") for m in mention_list):
            hit = True
        if f"@{digits}" in (text or ""):
            hit = True
    if not hit or not chat_id:
        return jsonify({"ok": True, "ignored": True})
    msgs = _build_messages()
    results = []
    for m in msgs:
        results.append(_send_text(chat_id, m))
    return jsonify({"ok": True, "sent": results})

@app.get("/health")
def health():
    return jsonify({"ok": True})

@app.get("/messages")
def messages():
    return jsonify({"ok": True, "messages": _build_messages()})

@app.get("/digest")
def digest():
    return jsonify({"ok": True, **_compile_digest()})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
