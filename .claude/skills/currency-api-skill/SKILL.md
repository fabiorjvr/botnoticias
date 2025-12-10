# currency-api-skill

## Propósito
Validar taxas de câmbio e conversões básicas.

## Fontes
- Primária: Open Exchange Rates / ExchangeRate-API
- Alternativa gratuita (sem chave): open.er-api.com

## Saída (exemplo)
{
  "base": "USD",
  "rates": {"BRL": 0.0, "EUR": 0.0}
}

## Execução
- Script: `scripts/test_currency_apis.py`
- Teste: `tests/test_currency_apis.py`
