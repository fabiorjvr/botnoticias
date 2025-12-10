import os
from dotenv import load_dotenv
from news_clients import fetch_newsdata, fetch_gnews_top, fetch_gnews_search
from whatsapp_format import render_chat, _fmt_date

load_dotenv()

def build_html(blocks):
    css = """
    body{background:#0b8f73;font-family:Arial,Helvetica,sans-serif;margin:0;padding:20px}
    .phone{width:420px;margin:0 auto;background:#ece5dd;border-radius:30px;box-shadow:0 10px 30px rgba(0,0,0,.3);overflow:hidden}
    .header{background:#075E54;color:#fff;padding:12px 16px;font-weight:700}
    .chat{padding:16px;height:auto}
    .api{margin-bottom:18px}
    .api-title{background:#128C7E;color:#fff;padding:8px 12px;border-radius:8px;font-weight:700}
    .section-title{color:#075E54;margin:10px 0 6px 0;font-weight:700}
    .card{background:#fff;border-radius:10px;padding:10px 12px;margin:6px 0;box-shadow:0 1px 1px rgba(0,0,0,.12)}
    .card b{color:#263238}
    .meta{font-size:12px;color:#455A64;margin-top:4px}
    .link{font-family:monospace;background:#f0f0f0;padding:2px 4px;border-radius:4px;display:inline-block;margin-top:4px}
    .error{background:#f8d7da;color:#721c24;border:1px solid #f5c6cb}
    """
    html = ["<html><head><meta charset='utf-8'><title>WhatsApp Preview</title><style>"+css+"</style></head><body>"]
    html.append("<div class='phone'>")
    html.append("<div class='header'>Notícias</div>")
    html.append("<div class='chat'>")
    for api in blocks:
        html.append("<div class='api'>")
        html.append(f"<div class='api-title'>📰 {api['title']}</div>")
        for sec in api["sections"]:
            html.append(f"<div class='section-title'>{sec['title']}</div>")
            for card in sec["cards"]:
                html.append(card)
        html.append("</div>")
    html.append("</div></div></body></html>")
    return "".join(html)

def card_lines(items, emoji_prefix="🔹"):
    cards = []
    for i,it in enumerate(items,1):
        title = it.get("title") or "(sem título)"
        src = it.get("source") or ""
        pub = it.get("published") or ""
        url = it.get("url") or ""
        cards.append(
            "".join([
                "<div class='card'>",
                f"{emoji_prefix} <b>{i}. {title}</b>",
                f"<div class='meta'>📌 Fonte: {src} • 🕒 { _fmt_date(pub) }</div>",
                f"<div class='link'>🔗 {url}</div>",
                "</div>"
            ])
        )
    return cards

def error_card(msg):
    return [f"<div class='card error'>❗ Erro: {msg}</div>"]

def main():
    kw_br = ["simples nacional","bradesco","dolar","selic","imposto","pib","agro","lucro real","lucro presumido","receitas","lucro liquido"]
    kw_us = ["elon musk","trump","tesla","fed","tax"]
    kw_ai = ["gemini","grok","chatgpt","deepseek","kimi","nano banana"]

    br_nd = fetch_newsdata("br","business","pt",5,24,kw_br)
    br_gn = fetch_gnews_top("br","business","pt",5,24,kw_br)
    us_nd = fetch_newsdata("us","business","en",5,24,kw_us)
    us_gn = fetch_gnews_top("us","business","en",5,24,kw_us)
    ai_nd = fetch_newsdata("us","technology","en",5,5*24,kw_ai)
    ai_gn = fetch_gnews_search("artificial intelligence","en",5,5,kw_ai)

    if br_nd.get("status") == "success":
        print("\n"+render_chat("NewsData.io","Brasil","Economia (24h)",br_nd["items"])+"\n")
    else:
        print("\nErro NewsData.io Brasil: "+br_nd.get("error","desconhecido")+"\n")
    if br_gn.get("status") == "success":
        print(render_chat("GNews.io","Brasil","Economia (24h)",br_gn["items"])+"\n")
    else:
        print("Erro GNews.io Brasil: "+br_gn.get("error","desconhecido")+"\n")

    if us_nd.get("status") == "success":
        print(render_chat("NewsData.io","EUA","Economia (24h)",us_nd["items"])+"\n")
    else:
        print("Erro NewsData.io EUA: "+us_nd.get("error","desconhecido")+"\n")
    if us_gn.get("status") == "success":
        print(render_chat("GNews.io","EUA","Economia (24h)",us_gn["items"])+"\n")
    else:
        print("Erro GNews.io EUA: "+us_gn.get("error","desconhecido")+"\n")

    if ai_nd.get("status") == "success":
        print(render_chat("NewsData.io","Global","Inteligência Artificial (5 dias)",ai_nd["items"])+"\n")
    else:
        print("Erro NewsData.io IA: "+ai_nd.get("error","desconhecido")+"\n")
    if ai_gn.get("status") == "success":
        print(render_chat("GNews.io","Global","Inteligência Artificial (5 dias)",ai_gn["items"])+"\n")
    else:
        print("Erro GNews.io IA: "+ai_gn.get("error","desconhecido")+"\n")

    blocks = [
        {
            "title": "Noticias NewsData.io",
            "sections": [
                {"title": f"🇧🇷 5 economia Brasil", "cards": card_lines(br_nd.get("items", []), "🟢") if br_nd.get("status")=="success" else error_card(br_nd.get("error","desconhecido"))},
                {"title": f"🇺🇸 5 economia EUA", "cards": card_lines(us_nd.get("items", []), "🟢") if us_nd.get("status")=="success" else error_card(us_nd.get("error","desconhecido"))},
                {"title": f"🤖 5 inteligência Artificial", "cards": card_lines(ai_nd.get("items", []), "🟢") if ai_nd.get("status")=="success" else error_card(ai_nd.get("error","desconhecido"))},
            ]
        },
        {
            "title": "Noticias GNews.io",
            "sections": [
                {"title": f"🇧🇷 5 economia Brasil", "cards": card_lines(br_gn.get("items", []), "🔵") if br_gn.get("status")=="success" else error_card(br_gn.get("error","desconhecido"))},
                {"title": f"🇺🇸 5 economia EUA", "cards": card_lines(us_gn.get("items", []), "🔵") if us_gn.get("status")=="success" else error_card(us_gn.get("error","desconhecido"))},
                {"title": f"🤖 5 inteligência Artificial", "cards": card_lines(ai_gn.get("items", []), "🔵") if ai_gn.get("status")=="success" else error_card(ai_gn.get("error","desconhecido"))},
            ]
        }
    ]
    html = build_html(blocks)
    os.makedirs("outputs", exist_ok=True)
    with open("outputs/whatsapp_preview.html","w",encoding="utf-8") as f:
        f.write(html)
    with open("outputs/whatsapp_preview.txt","w",encoding="utf-8") as f:
        f.write(render_chat("NewsData.io","Brasil","Economia (24h)",br_nd.get("items", []))+"\n\n")
        f.write(render_chat("GNews.io","Brasil","Economia (24h)",br_gn.get("items", []))+"\n\n")
        f.write(render_chat("NewsData.io","EUA","Economia (24h)",us_nd.get("items", []))+"\n\n")
        f.write(render_chat("GNews.io","EUA","Economia (24h)",us_gn.get("items", []))+"\n\n")
        f.write(render_chat("NewsData.io","Global","Inteligência Artificial (5 dias)",ai_nd.get("items", []))+"\n\n")
        f.write(render_chat("GNews.io","Global","Inteligência Artificial (5 dias)",ai_gn.get("items", []))+"\n\n")

if __name__ == "__main__":
    main()
