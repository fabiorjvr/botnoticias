# news-usa-skill

## Propósito
Coletar manchetes de negócios dos EUA com padrão OpenSkills.

## Fontes
- Primária: NewsData.io
- Fallback: GNews.io

## Entradas
- `category` (default: `business`)
- `language` (default: `en`)
- `country` (default: `us`)
- `max_results` (default: `5`)

## Saída (JSON)
{
  "status": "success",
  "source_api": "NewsData.io",
  "total_results": 5,
  "articles": [{"title": "...", "url": "..."}]
}

## Requisitos (env)
- `NEWSDATA_API_KEY`
- `GNEWS_API_KEY`

## Execução
- Script: `scripts/fetch_news_usa.py`
- Teste: `tests/test_news_usa.py`
