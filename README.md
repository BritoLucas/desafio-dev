# CNAB Importer

Aplicação web para importação e visualização de arquivos CNAB (movimentações financeiras de lojas). Faz upload de um arquivo CNAB de largura fixa, parseia e persiste as transações no PostgreSQL, e exibe um painel agrupado por loja com totalizador de saldo.

## Stack

- **Backend:** Python 3.12, FastAPI, SQLAlchemy async, Alembic, Poetry
- **Frontend:** React 18, Vite, TypeScript, CSS Modules
- **Banco de dados:** PostgreSQL 16
- **Auth:** GitHub OAuth 2.0 + JWT
- **Infra:** Docker Compose

## Pré-requisitos

- Docker e Docker Compose instalados
- Conta no GitHub para criar um OAuth App

## Setup

### 1. Criar GitHub OAuth App

Acesse https://github.com/settings/applications/new e preencha:

- **Application name:** CNAB Importer (ou qualquer nome)
- **Homepage URL:** `http://localhost:5173`
- **Authorization callback URL:** `http://localhost:8000/api/v1/auth/github/callback`

Salve o **Client ID** e gere um **Client Secret**.

### 2. Configurar variáveis de ambiente

```bash
cp .env.example .env
```

Edite `.env` e preencha:

```
GITHUB_CLIENT_ID=seu_client_id_aqui
GITHUB_CLIENT_SECRET=seu_client_secret_aqui
JWT_SECRET=uma-string-aleatoria-de-pelo-menos-32-chars
```

### 3. Subir a aplicação

```bash
docker compose up --build
```

Aguarde todos os serviços iniciarem. As migrations são executadas automaticamente na inicialização do backend.

- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **Docs interativas (Swagger):** http://localhost:8000/docs

## Como usar

1. Acesse http://localhost:5173
2. Clique em **Entrar com GitHub** e autorize a aplicação
3. Na tela de upload, selecione o arquivo CNAB (`.txt`)
4. Clique em **Importar**
5. Clique em **Ver saldo por loja** para visualizar as operações agrupadas por loja com totalizador de saldo

## Rodando os testes

```bash
# Testes unitários do backend (sem banco de dados)
docker compose exec backend python -m pytest tests/unit/ -v

# Todos os testes do backend (requer o serviço db rodando)
docker compose exec backend python -m pytest tests/ -v

# Testes do frontend
docker compose exec frontend npm test
```

Ou localmente (backend):

```bash
cd backend
# Configure as variáveis de ambiente no .env ou exporte-as
python -m pytest tests/unit/ -v
```

## API

Todos os endpoints protegidos requerem o header:

```
Authorization: Bearer <jwt_token>
```

O token é obtido pelo fluxo OAuth em `GET /api/v1/auth/github/login`. A documentação interativa (Swagger UI) está disponível em http://localhost:8000/docs.

### Autenticação

| Método | Endpoint | Auth | Descrição |
|--------|----------|------|-----------|
| GET | `/api/v1/auth/github/login` | — | Inicia OAuth, redireciona para GitHub |
| GET | `/api/v1/auth/github/callback` | — | Callback OAuth, emite JWT e redireciona para o frontend |
| GET | `/api/v1/auth/me` | JWT | Retorna dados do usuário autenticado |

### CNAB

| Método | Endpoint | Auth | Descrição |
|--------|----------|------|-----------|
| POST | `/api/v1/cnab/upload` | JWT | Upload e importação de arquivo CNAB |

### Lojas

| Método | Endpoint | Auth | Descrição |
|--------|----------|------|-----------|
| GET | `/api/v1/stores` | JWT | Lista lojas com saldo (paginado) |
| GET | `/api/v1/stores/{store_name}/transactions` | JWT | Lista transações de uma loja (paginado, com filtros) |

#### Parâmetros — `GET /api/v1/stores`

| Parâmetro | Tipo | Padrão | Descrição |
|-----------|------|--------|-----------|
| `page` | int | `1` | Número da página |
| `page_size` | int | `10` | Registros por página |
| `search` | string | — | Filtro parcial por nome da loja (case-insensitive) |

#### Parâmetros — `GET /api/v1/stores/{store_name}/transactions`

| Parâmetro | Tipo | Padrão | Descrição |
|-----------|------|--------|-----------|
| `page` | int | `1` | Número da página |
| `page_size` | int | `25` | Registros por página |
| `nature` | string | — | Filtra por natureza: `entrada` ou `saida` |
| `type_code` | int | — | Filtra por código de tipo (1–9) |
| `date_from` | date | — | Data inicial (formato `YYYY-MM-DD`) |
| `date_to` | date | — | Data final (formato `YYYY-MM-DD`) |

### Exemplos com curl

```bash
# Substitua TOKEN pelo JWT obtido via OAuth

# Upload do arquivo CNAB
curl -X POST http://localhost:8000/api/v1/cnab/upload \
  -H "Authorization: Bearer TOKEN" \
  -F "file=@CNAB.txt"

# Listar lojas (página 1, 10 por página)
curl "http://localhost:8000/api/v1/stores?page=1&page_size=10" \
  -H "Authorization: Bearer TOKEN"

# Buscar lojas pelo nome
curl "http://localhost:8000/api/v1/stores?search=bar" \
  -H "Authorization: Bearer TOKEN"

# Transações de uma loja (página 1, 25 por página)
curl "http://localhost:8000/api/v1/stores/BAR%20DO%20JOÃO/transactions?page=1" \
  -H "Authorization: Bearer TOKEN"

# Transações filtrando por natureza e período
curl "http://localhost:8000/api/v1/stores/BAR%20DO%20JOÃO/transactions?nature=saida&date_from=2019-03-01&date_to=2019-03-31" \
  -H "Authorization: Bearer TOKEN"

# Verificar usuário autenticado
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer TOKEN"
```

### Exemplo de resposta — Upload

```json
{
  "imported": 21,
  "errors": [],
  "duplicates": [],
  "transactions": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "type": { "code": 3, "description": "Financiamento", "nature": "saida" },
      "occurred_at": "2019-03-01T18:34:53Z",
      "amount": "142.00",
      "cpf": "09620676017",
      "card": "4753****3153",
      "store_owner": "JOÃO MACEDO",
      "store_name": "BAR DO JOÃO"
    }
  ]
}
```

### Exemplo de resposta — Lista de lojas

```json
{
  "page": 1,
  "page_size": 10,
  "total": 4,
  "items": [
    {
      "store_name": "BAR DO JOÃO",
      "store_owner": "JOÃO MACEDO",
      "balance": "102.00"
    }
  ]
}
```

### Exemplo de resposta — Transações de uma loja

```json
{
  "page": 1,
  "page_size": 25,
  "total": 8,
  "items": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "type": { "code": 3, "description": "Financiamento", "nature": "saida" },
      "occurred_at": "2019-03-01T18:34:53Z",
      "amount": "142.00",
      "cpf": "09620676017",
      "card": "4753****3153",
      "store_owner": "JOÃO MACEDO",
      "store_name": "BAR DO JOÃO"
    }
  ]
}
```

## Arquitetura

```
backend/src/
├── core/       # Domínio puro: entidades, interfaces, serviços (sem FastAPI, sem SQLAlchemy)
├── data/       # Implementações de repositório PostgreSQL
├── api/        # Camada HTTP: controllers FastAPI, schemas Pydantic, dependências
└── infra/      # Infraestrutura de baixo nível: conexão com banco (SQLAlchemy async)
```

**Regras da Clean Architecture:**
- Serviços em `core/` não conhecem FastAPI nem SQLAlchemy
- Controllers apenas traduzem HTTP → service → HTTP
- Nunca passar `dict` bruto entre serviços — apenas entidades tipadas (`@dataclass`)
- Serviços são `@dataclass` com método `handle()` e helpers privados `_método()`

## Formato CNAB

Arquivo de largura fixa, 81 caracteres por linha:

| Campo | Posição | Tamanho |
|-------|---------|---------|
| Tipo | 1 | 1 |
| Data | 2–9 | 8 |
| Valor | 10–19 | 10 (dividir por 100) |
| CPF | 20–30 | 11 |
| Cartão | 31–42 | 12 |
| Hora | 43–48 | 6 (UTC-3) |
| Dono da loja | 49–62 | 14 |
| Nome da loja | 63–81 | 19 |
