import os
import requests
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

def _parse_iso(dt: str) -> datetime:
    try:
        if dt.endswith("Z"):
            d = datetime.fromisoformat(dt.replace("Z", "+00:00"))
        else:
            d = datetime.fromisoformat(dt)
        if d.tzinfo is not None:
            d = d.astimezone(timezone.utc).replace(tzinfo=None)
        return d
    except Exception:
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M:%S%z", "%Y-%m-%dT%H:%M:%S%z"):
            try:
                return datetime.strptime(dt, fmt)
            except Exception:
                continue
        return datetime.utcnow()

def _within_window(published: str, max_age_hours: int) -> bool:
    try:
        d = _parse_iso(published)
    except Exception:
        return False
    return datetime.utcnow() - d <= timedelta(hours=max_age_hours)

def _filter_keywords(items: List[Dict[str, Any]], keywords: Optional[List[str]]) -> List[Dict[str, Any]]:
    if not keywords:
        return items[:]
    ks = [k.lower() for k in keywords]
    out: List[Dict[str, Any]] = []
    for it in items:
        t = (it.get("title") or "").lower()
        if any(k in t for k in ks):
            out.append(it)
    return out

BLACKLIST = [
    'estupro','abuso','matou','morreu','preso','polícia','crime',
    'assassinato','tiroteio','famoso','celebridade','bbb','reality',
    'separação','namorado','atriz','cantor','influencer','tragédia'
]

def _not_blacklisted(it: Dict[str, Any]) -> bool:
    t = (it.get('title') or '').lower()
    d = (it.get('description') or '').lower()
    for b in BLACKLIST:
        if b in t or b in d:
            return False
    return True

def _or_query(keywords: Optional[List[str]]) -> Optional[str]:
    if not keywords:
        return None
    return " OR ".join([k for k in keywords if k])

def fetch_newsdata(country: str, category: str, language: str, max_results: int, max_age_hours: int, keywords: Optional[List[str]] = None) -> Dict[str, Any]:
    key = os.getenv("NEWSDATA_API_KEY")
    if not key:
        return {"status": "error", "api": "NewsData.io", "error": "NEWSDATA_API_KEY ausente", "items": []}
    url = "https://newsdata.io/api/1/news"
    params = {"apikey": key, "country": country, "category": category, "language": language}
    qtitle = _or_query(keywords)
    if qtitle:
        params["q"] = qtitle
    out: List[Dict[str, Any]] = []
    page = None
    tries = 0
    while len(out) < max_results * 4 and tries < 5:
        if page:
            params["page"] = page
        r = requests.get(url, params=params, timeout=15)
        if r.status_code == 422 and "q" in params:
            # Fallback sem q se combinação for inválida
            p2 = params.copy()
            p2.pop("q", None)
            r = requests.get(url, params=p2, timeout=15)
        if r.status_code != 200:
            return {"status": "error", "api": "NewsData.io", "error": f"HTTP {r.status_code}", "items": []}
        data = r.json()
        for item in data.get("results", []):
            pub = item.get("pubDate") or ""
            if pub and _within_window(pub, max_age_hours):
                candidate = {
                    "title": item.get("title"),
                    "description": item.get("description"),
                    "source": item.get("source_id"),
                    "url": item.get("link"),
                    "published": pub,
                    "category": item.get("category", [])
                }
                if _not_blacklisted(candidate):
                    out.append(candidate)
                if len(out) >= max_results * 4:
                    break
        page = data.get("nextPage")
        if not page:
            break
        tries += 1
    out = out[:max_results]
    return {"status": "success", "api": "NewsData.io", "items": out}

def fetch_gnews_top(country: str, category: str, language: str, max_results: int, max_age_hours: int, keywords: Optional[List[str]] = None, sites: Optional[List[str]] = None) -> Dict[str, Any]:
    token = os.getenv("GNEWS_API_KEY")
    if not token:
        return {"status": "error", "api": "GNews.io", "error": "GNEWS_API_KEY ausente", "items": []}
    # Preferir busca por palavras no título
    q = _or_query(keywords)
    if q:
        url = "https://gnews.io/api/v4/search"
        if sites:
            site_parts = [f"site:{s}" for s in sites]
            q = f"economia ({' OR '.join(site_parts)})"
        params = {"token": token, "q": q, "lang": language, "country": country, "max": max_results * 10, "in": "title"}
    else:
        url = "https://gnews.io/api/v4/top-headlines"
        params = {"token": token, "country": country, "category": category, "lang": language, "max": max_results * 3}
    r = requests.get(url, params=params, timeout=15)
    if r.status_code != 200:
        return {"status": "error", "api": "GNews.io", "error": f"HTTP {r.status_code}", "items": []}
    data = r.json()
    out: List[Dict[str, Any]] = []
    for item in data.get("articles", []):
        pub = item.get("publishedAt") or ""
        if pub and _within_window(pub, max_age_hours):
            candidate = {
                "title": item.get("title"),
                "description": item.get("description"),
                "source": (item.get("source") or {}).get("name"),
                "url": item.get("url"),
                "published": pub,
                "category": [category]
            }
            if _not_blacklisted(candidate):
                out.append(candidate)
            if len(out) >= max_results * 5:
                break
    out = out[:max_results]
    return {"status": "success", "api": "GNews.io", "items": out}

def fetch_gnews_search(query: str, language: str, max_results: int, max_age_days: int, keywords: Optional[List[str]] = None) -> Dict[str, Any]:
    token = os.getenv("GNEWS_API_KEY")
    if not token:
        return {"status": "error", "api": "GNews.io", "error": "GNEWS_API_KEY ausente", "items": []}
    url = "https://gnews.io/api/v4/search"
    q = _or_query(keywords) or query
    params = {"token": token, "q": q, "lang": language, "max": max_results * 10, "in": "title"}
    r = requests.get(url, params=params, timeout=15)
    if r.status_code != 200:
        return {"status": "error", "api": "GNews.io", "error": f"HTTP {r.status_code}", "items": []}
    data = r.json()
    out: List[Dict[str, Any]] = []
    hours = max_age_days * 24
    for item in data.get("articles", []):
        pub = item.get("publishedAt") or ""
        if pub and _within_window(pub, hours):
            candidate = {
                "title": item.get("title"),
                "description": item.get("description"),
                "source": (item.get("source") or {}).get("name"),
                "url": item.get("url"),
                "published": pub,
                "category": ["technology"]
            }
            if _not_blacklisted(candidate):
                out.append(candidate)
            if len(out) >= max_results * 5:
                break
    out = out[:max_results]
    return {"status": "success", "api": "GNews.io", "items": out}

def fetch_apitube(category: str, country: str, language: str, max_results: int, max_age_hours: int, keywords: Optional[List[str]] = None) -> Dict[str, Any]:
    key = os.getenv("APITUBE_API_KEY")
    base = os.getenv("APITUBE_URL", "https://api.apitube.io/news")
    if not key:
        return {"status": "error", "api": "APITube News", "error": "APITUBE_API_KEY ausente", "items": []}
    params = {"category": category, "country": country, "lang": language, "q": _or_query(keywords) or ""}
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(base, params=params, headers=headers, timeout=15)
        if r.status_code != 200:
            return {"status": "error", "api": "APITube News", "error": f"HTTP {r.status_code}", "items": []}
        data = r.json()
        out: List[Dict[str, Any]] = []
        for item in data.get("articles", []):
            pub = item.get("published") or item.get("publishedAt") or ""
            if pub and _within_window(pub, max_age_hours):
                candidate = {
                    "title": item.get("title"),
                    "description": item.get("description"),
                    "source": item.get("source") or item.get("site") or "APITube",
                    "url": item.get("url"),
                    "published": pub,
                    "category": [category]
                }
                if _not_blacklisted(candidate):
                    out.append(candidate)
            if len(out) >= max_results:
                break
        return {"status": "success", "api": "APITube News", "items": out[:max_results]}
    except requests.exceptions.RequestException as e:
        return {"status": "error", "api": "APITube News", "error": str(e), "items": []}
