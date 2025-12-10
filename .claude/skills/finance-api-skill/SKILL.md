# finance-api-skill

## Propósito
Validar coleta de dados de ações e índices via yfinance e APIs financeiras.

## Fontes
- Primária: yfinance
- Alternativas: Alpha Vantage, Finnhub, Twelve Data

## Entradas
- `symbol` (default: `AAPL`)

## Saída (exemplo)
{
  "rows": 1,
  "columns": ["Open", "High", "Low", "Close", "Volume"]
}

## Execução
- Script: `scripts/test_finance_apis.py`
- Teste: `tests/test_finance_apis.py`
