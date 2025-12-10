# BOT Notícias – WhatsApp Finance News Bot

## Visão Geral
Bot profissional de notícias econômicas para WhatsApp, baseado em WPPConnect (Node/Puppeteer) e Flask (Python). Coleta, filtra e formata notícias de fontes confiáveis em mensagens compactas, com foco em leitura rápida e sem “fofoca”.

## Recursos
- Multi-fonte: NewsData.io, GNews (com filtro por site), APITube News
- Filtros de relevância por palavras-chave por cenário (Brasil/EUA/IA)
- Blacklist rígida para remover conteúdos indesejados
- Janela temporal: Brasil/EUA 24h, IA 5 dias
- Deduplicação diária por URL/título (evita repetição)
- Formato compacto no WhatsApp com negrito, emojis e separadores
- Links “Saiba mais” em bloco separado para evitar previews pesados

## Estrutura do Projeto
```
noticias/
├── .env                 # Configurações e API keys (não versionado)
├── .env.example         # Template de variáveis
├── .gitignore           # Ignora node_modules, wppconnect-server, dados locais
├── README.md            # Este guia
├── requirements.txt     # Dependências Python
│
├── integrations/
│   └── wppconnect/
│       └── server.py    # Webhook Flask: /health, /messages, /digest
│
├── scripts/
│   ├── news_clients.py  # Clientes NewsData, GNews (site filter), APITube
│   ├── whatsapp_format.py# Formatação compacta p/ WhatsApp
│   └── run_whatsapp_preview.py
│
├── wpp-bot/
│   ├── package.json     # Node + @wppconnect-team/wppconnect
│   └── index.js         # Bot que lê /digest e envia ao grupo
│
├── outputs/             # Artefatos locais (HTML/TXT)
└── .claude/skills/...   # Laboratório de skills (opcional)
```

## Pré-requisitos
- Windows com Python 3.11+ e Node.js (compatível com WPPConnect)
- WhatsApp no celular para escanear QR
- API keys:
  - `NEWSDATA_API_KEY`
  - `GNEWS_API_KEY`
  - `APITUBE_API_KEY`

## Instalação (Windows PowerShell)
1. Ambiente Python
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
2. Configurar `.env`
```
copy .env.example .env
# Edite .env e preencha suas chaves e sessão WPP
```
Variáveis principais do `.env`:
```
NEWSDATA_API_KEY=...
GNEWS_API_KEY=...
APITUBE_API_KEY=...

WPP_BASE_URL=http://localhost:21465
WPP_SESSION=atlas-news
WPP_MENTION_PHONE=5511915022668
```

3. Subir Webhook Flask
```
python integrations/wppconnect/server.py
# Endpoints:
# GET /health   -> {ok:true}
# GET /messages -> blocos consolidados por API (fallback confiável)
# GET /digest   -> estrutura por API/seção/itens (pode exigir restart após alterações)
```

4. Subir Bot (abre navegador com QR)
```
cd wpp-bot
npm install
npm run start
# Escaneie o QR no navegador com seu WhatsApp
```

5. Testar no grupo
- Envie: `Atualiza ai` ou `Atualiza aí`
- O bot responde com 2–3 mensagens, uma por API:
  - “📰 Noticias NewsData.io”
  - “📰 Noticias GNews.io”
  - “📰 Noticias APITube.io” (se houver)
- Cada notícia:
  - `N️⃣ *Título*`
  - `🗞️ via Fonte • dd/MM HH:mm`
  - Links “🔗 Saiba mais: …” em mensagem separada (evita cards grandes)

## Coleta e Filtros
- Brasil (24h): palavras-chave como `simples nacional, bradesco, dolar, selic, imposto, pib, agro, lucro real, lucro presumido, receitas, lucro liquido`
- EUA (24h): `elon musk, trump, tesla, fed, tax`
- IA (5 dias): `gemini, grok, chatgpt, deepseek, kimi, nano banana`
- Blacklist (exemplos): `estupro, abuso, assassinato, bbb, celebridade, tragédia` — remove automaticamente títulos/descrições inadequadas
- GNews Brasil com filtro por site: `valor.globo.com`, `estadao.com.br`, `infomoney.com.br`, `investing.com`

## Deduplicação
- Registro diário em `wpp-bot/data/seen.json`
- Evita enviar a mesma notícia (por URL/título) mais de uma vez no dia

## Troubleshooting
- “HTTP 404” no bot: o webhook pode não ter `/digest`; ele já faz fallback automático para `/messages`
- “HTTP 422” no NewsData: o cliente remove `q` e tenta novamente
- Preview gigante de link: os links são enviados em bloco separado “Saiba mais” para manter a leitura compacta
- Node warnings de versão: WPPConnect recomenda versão específica de Node, mas funciona em versões recentes; se houver erro, use Node LTS recomendado pelo WPPConnect

## Scripts úteis
```
# Preview HTML local
python scripts/run_whatsapp_preview.py
python -m http.server 8000
# Abrir: http://localhost:8000/outputs/whatsapp_preview.html
```

## Roadmap
- Botões “Ler mais” (WPPConnect) por item
- Comando “/status” com contagem por API e horário
- Fallback progressivo para garantir 5 itens em cada seção

## Licença
MIT

## Contribuição
PRs são bem-vindos. Mantenha padrão do formato compacto, respeite blacklist e não commite `.env`.
