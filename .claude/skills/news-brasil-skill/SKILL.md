# news-brasil-skill

## Propósito
Coletar notícias de economia/negócios do Brasil com padrão OpenSkills, usando múltiplas fontes com fallback.

## Fontes
- Primária: NewsData.io
- Fallback: GNews.io
- Opcional: NewsAPI.org

## Entradas
- `category` (default: `business`)
- `language` (default: `pt`)
- `country` (default: `br`)
- `max_results` (default: `5`)

## Saída (JSON)
{
  "status": "success",
  "source_api": "NewsData.io",
  "latency_ms": 0,
  "total_results": 5,
  "articles": [
    {"title": "...", "description": "...", "source": "...", "url": "...", "published": "...", "category": ["business"]}
  ],
  "metadata": {"apis_tried": ["NewsData.io"], "cache_hit": false}
}

## Requisitos (env)
- `NEWSDATA_API_KEY`
- `GNEWS_API_KEY`

## Execução
- Script: `scripts/fetch_news_brasil.py`
- Teste: `tests/test_news_brasil.py`

## Observações
- Latência alvo < 1000ms
- Limitar resultados a evitar rate limit (5-10)
