# crypto-api-skill

## Propósito
Validar endpoints de criptomoedas para preços e market cap.

## Fontes
- Primária: CoinGecko (sem chave)
- Alternativas: CoinCap.io, Coinlore, CoinPaprika

## Entradas
- `vs_currency` (default: `usd`)
- `per_page` (default: `5`)

## Saída (JSON)
[
  {"id": "bitcoin", "symbol": "btc", "current_price": 0.0}
]

## Execução
- Script: `scripts/test_crypto_apis.py`
- Teste: `tests/test_crypto_apis.py`
