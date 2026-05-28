# AI Incident Resolution Platform

> Resolução assistida por IA para incidentes de engenharia, com memória vetorial, agentes especializados e postmortem automático.

![status](https://img.shields.io/badge/status-production--ready-22c55e)
![python](https://img.shields.io/badge/python-3.11-blue)
![next](https://img.shields.io/badge/next.js-14-black)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

A AIRP é uma plataforma SaaS para times de engenharia que recebem um volume grande de incidentes técnicos (webhooks travados, integrações quebradas, tokens expirados, filas com delay, automações falhando). Em vez de o engenheiro de plantão começar do zero a cada incidente, a plataforma:

1. **Recebe** o incidente em linguagem natural
2. **Categoriza** e classifica severidade
3. **Busca** incidentes históricos semelhantes via embeddings (RAG sobre Pinecone)
4. **Diagnostica** a causa raiz provável
5. **Sugere** um plano de correção priorizado
6. **Gera** um postmortem padronizado pronto para circular

Tudo isso orquestrado por **5 agentes especializados**, cada um com prompt próprio e saída estruturada em JSON.

---

## Visão geral

![architecture](docs/diagrams/architecture.svg)

```
 ┌──────────────┐     ┌──────────────────┐     ┌────────────────┐
 │  Next.js UI  │ ──► │  FastAPI (REST)  │ ──► │  Orquestrador  │
 │  (SaaS dark) │     │ Clean Arch.      │     │  (5 agentes)   │
 └──────────────┘     └────────┬─────────┘     └───────┬────────┘
                               │                       │
                       ┌───────┴───────┐       ┌───────┴────────┐
                       │  PostgreSQL   │       │   Pinecone     │
                       │  (estado)     │       │   (memória)    │
                       └───────────────┘       └────────────────┘
                                       │
                                ┌──────┴───────┐
                                │  OpenAI API  │
                                └──────────────┘
```

---

## Stack

| Camada           | Tecnologia                                |
|------------------|-------------------------------------------|
| Frontend         | Next.js 14, TypeScript, Tailwind, shadcn/ui (tema dark) |
| Orquestração visual | LangFlow (`langflow/flows/incident_resolution.json`) |
| Backend          | FastAPI, Pydantic v2, SQLAlchemy 2, Alembic |
| LLM              | OpenAI (gpt-4o-mini por padrão)            |
| Embeddings       | `text-embedding-3-small`                  |
| Vector DB        | Pinecone (serverless)                     |
| RDBMS            | PostgreSQL 16                             |
| Infra            | Docker, Docker Compose                    |
| Observabilidade  | Structlog + middleware de timing          |

---

## Setup local

### Pré-requisitos

- Docker + Docker Compose
- Uma chave da OpenAI
- Uma chave do Pinecone (serverless free funciona)

### Passos

```bash
git clone <repo>
cd ai-incident-resolution-platform
cp .env.example .env
# edite o .env preenchendo OPENAI_API_KEY e PINECONE_API_KEY

docker compose up --build
```

A primeira inicialização irá:

1. Subir o PostgreSQL e aplicar as migrações Alembic
2. Subir o backend FastAPI em `http://localhost:8000` (docs em `/docs`)
3. Rodar o seed com 50 incidentes fictícios e gravar os embeddings no Pinecone
4. Subir o frontend Next.js em `http://localhost:3000`
5. Subir o LangFlow em `http://localhost:7860` (importe `langflow/flows/incident_resolution.json`)

### Comandos úteis

```bash
# rodar apenas o backend localmente
cd backend && uvicorn app.main:app --reload

# rodar o seed manualmente
docker compose exec backend python -m app.seeds.run

# criar uma nova migração
docker compose exec backend alembic revision --autogenerate -m "<msg>"

# rodar testes
docker compose exec backend pytest
```

---

## Os 5 agentes

| Agente            | Responsabilidade                                          | Output principal           |
|-------------------|-----------------------------------------------------------|----------------------------|
| **Intake**        | Limpa, normaliza, categoriza e atribui severidade         | `category`, `severity`     |
| **Memory**        | Gera embedding e busca top-K incidentes similares no Pinecone | `similar[]`            |
| **Diagnostics**   | Investiga causa raiz com base no incidente + histórico    | `root_cause`, `confidence` |
| **Resolution**    | Sugere plano de correção priorizado                       | `fixes[]`, `timeline[]`    |
| **Postmortem**    | Compila o postmortem final em markdown                    | `postmortem_md`            |

Cada agente:

- Tem prompt isolado em `backend/app/infrastructure/llm/prompts.py`
- Retorna JSON validado por Pydantic
- Pode ser executado isoladamente via endpoint REST
- É plugável: trocar o LLM ou o vector store é um único arquivo

Mais detalhes em [docs/agents.md](docs/agents.md).

---

## Fluxo de resolução (UX)

```
        ┌───────────────────────────────────┐
        │   Engenheiro descreve incidente   │
        └─────────────────┬─────────────────┘
                          ▼
        ┌───────────────────────────────────┐
        │  Intake → categoria + severidade  │
        └─────────────────┬─────────────────┘
                          ▼
        ┌───────────────────────────────────┐
        │  Memory → top-5 incidentes sim.   │
        └─────────────────┬─────────────────┘
                          ▼
        ┌───────────────────────────────────┐
        │  Diagnostics → causa raiz         │
        └─────────────────┬─────────────────┘
                          ▼
        ┌───────────────────────────────────┐
        │  Resolution → plano + timeline    │
        └─────────────────┬─────────────────┘
                          ▼
        ┌───────────────────────────────────┐
        │  Postmortem → markdown + PDF      │
        └───────────────────────────────────┘
```

A UI mostra cada etapa em uma **timeline** com badges de confiança, gráficos de severidade e citação dos incidentes similares (RAG explicável).

---

## Endpoints principais

| Método | Path                          | Descrição                                |
|--------|-------------------------------|------------------------------------------|
| POST   | `/api/v1/incidents`           | Cria um incidente e dispara a pipeline   |
| GET    | `/api/v1/incidents`           | Lista incidentes com filtros             |
| GET    | `/api/v1/incidents/{id}`      | Detalhe completo (analysis + postmortem) |
| POST   | `/api/v1/incidents/{id}/reanalyze` | Reexecuta os agentes                |
| GET    | `/api/v1/incidents/{id}/postmortem.pdf` | Exporta postmortem em PDF       |
| GET    | `/api/v1/metrics/overview`    | Métricas executivas                      |
| GET    | `/api/v1/metrics/top-causes`  | Top causas raiz no período               |
| GET    | `/api/v1/metrics/mttr`        | Tempo médio de resolução                 |

Schema OpenAPI completo em `http://localhost:8000/docs`.

---

## Estrutura do projeto

```
ai-incident-resolution-platform/
├── backend/
│   ├── app/
│   │   ├── core/                # config, db, logging
│   │   ├── domain/              # entidades + interfaces (Clean Arch)
│   │   ├── application/         # use cases
│   │   ├── infrastructure/      # SQLAlchemy, OpenAI, Pinecone, agents
│   │   ├── api/v1/              # rotas REST
│   │   └── seeds/               # 50 incidentes fictícios
│   ├── alembic/                 # migrações
│   └── tests/
├── frontend/
│   └── src/
│       ├── app/                 # Next.js App Router (dashboard, incidents, ...)
│       ├── components/          # UI dark, shadcn-like
│       └── lib/                 # client API
├── langflow/flows/              # flow exportado
├── docs/                        # arquitetura, agentes, deploy, roadmap
├── scripts/                     # helpers
├── docker-compose.yml
└── .env.example
```

---

## Documentação

- [docs/architecture.md](docs/architecture.md) — decisões de arquitetura, Clean Arch, fronteiras
- [docs/agents.md](docs/agents.md) — prompts, schemas e exemplos de saída
- [docs/deploy.md](docs/deploy.md) — deploy em Fly.io / Render / AWS
- [docs/roadmap.md](docs/roadmap.md) — v2: integração com PagerDuty, Slack, runbooks

---

## Roadmap

- **v1.1** — integração com Slack (`/airp` slash command) e PagerDuty
- **v1.2** — runbooks executáveis (ações tipo "restart consumer" via Temporal)
- **v1.3** — multi-tenant + SSO
- **v2.0** — agente proativo monitorando logs (Datadog/OpenSearch) e abrindo incidentes sozinho

---

## Licença

MIT.
