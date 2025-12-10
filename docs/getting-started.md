# Getting Started

## Clonar OpenSkills
OpenSkills foi projetado para macOS com Apple Silicon. Em Windows, use apenas a estrutura de pastas como referência ou rode em WSL2/VM macOS.

```
git clone https://github.com/BandarLabs/open-skills.git
```

## Instalar Ambiente
```
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
```

## Configurar API Keys
```
Copy .env.example to .env
Edit .env com suas chaves
```

## Rodar Primeiro Teste
```
pytest -v
```

## Observação sobre MCP Server
O servidor MCP de OpenSkills roda apenas em macOS (containers nativos Apple). Em Windows, utilize WSL2 ou foque nos scripts e estrutura de skills.
