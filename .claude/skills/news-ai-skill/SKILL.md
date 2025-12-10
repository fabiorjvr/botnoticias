# news-ai-skill

## Propósito
Pesquisar notícias sobre IA/tecnologia com filtros por relevância.

## Fontes
- Primária: NewsData.io (query por "artificial intelligence")
- Fallback: GNews.io

## Entradas
- `query` (default: `artificial intelligence`)
- `language` (default: `en`)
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
- Script: `scripts/fetch_news_ai.py`
- Teste: `tests/test_news_ai.py`
