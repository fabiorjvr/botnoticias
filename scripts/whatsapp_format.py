from datetime import datetime
from typing import List, Dict

def _fmt_date(iso: str) -> str:
    try:
        if iso.endswith("Z"):
            d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        else:
            d = datetime.fromisoformat(iso)
        return d.strftime("%d/%m %H:%M")
    except Exception:
        return iso

def render_chat(api_name: str, locale: str, topic: str, items: List[Dict]) -> str:
    header = f"*{api_name}* • {locale} • {topic}"
    lines = [header]
    for idx, it in enumerate(items, 1):
        title = it.get("title") or "(sem título)"
        src = it.get("source") or ""
        pub = _fmt_date(it.get("published") or "")
        url = safe_url(it.get("url") or "")
        lines.append(f"{idx}. *{title}*")
        lines.append(f"   📌 {src} • 🕒 {pub}")
        lines.append(f"   🔗 {url}")
    return "\n".join(lines)

def safe_url(url: str) -> str:
    if not url:
        return url
    try:
        # Inserir zero-width space para evitar preview grande do WhatsApp
        return url.replace("https://", "https:\u200B//").replace("http://", "http:\u200B//")
    except Exception:
        return url

def render_api_group(api_title: str, sections: List[Dict[str, List[Dict]]]) -> str:
    lines: List[str] = [f"*{api_title}*"]
    for sec in sections:
        title = sec.get("title") or ""
        items = sec.get("items") or []
        lines.append(title)
        for idx, it in enumerate(items, 1):
            t = it.get("title") or "(sem título)"
            s = it.get("source") or ""
            p = _fmt_date(it.get("published") or "")
            u = safe_url(it.get("url") or "")
            lines.append(f"{idx}. *{t}*")
            lines.append(f"   📌 {s} • 🕒 {p}")
            lines.append(f"   🔗 {u}")
    return "\n".join(lines)
