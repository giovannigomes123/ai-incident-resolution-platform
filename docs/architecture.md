# Arquitetura

> Clean Architecture aplicada a uma plataforma de resolução de incidentes assistida por IA.
> O alvo é poder trocar **qualquer** uma das peças externas (LLM, vector DB, RDBMS, frontend)
> sem tocar no domínio.

---

## Princípios

1. **O domínio não importa infraestrutura.** Nenhuma classe em `app/domain/` importa OpenAI, Pinecone, SQLAlchemy ou FastAPI.
2. **Casos de uso orquestram, não calculam.** Toda lógica de negócio fica nas entidades ou em serviços de domínio; casos de uso encadeiam.
3. **Adaptadores são plugáveis.** `infrastructure/llm/openai_client.py` pode virar `infrastructure/llm/anthropic_client.py` e nada mais muda.
4. **Outputs estruturados sempre.** Cada agente retorna Pydantic; sem isso, o pipeline desmonta.

---

## Camadas

```
┌─────────────────────────────────────────────────────────────┐
│  api/v1                            (FastAPI rotas)          │  ← entrega
├─────────────────────────────────────────────────────────────┤
│  application/use_cases             (orquestrador, métricas) │  ← orquestração
├─────────────────────────────────────────────────────────────┤
│  domain/entities + repositories    (Incident, Analysis…)    │  ← regras puras
├─────────────────────────────────────────────────────────────┤
│  infrastructure/database, llm,     (SQLAlchemy, OpenAI,     │  ← adaptadores
│  vector, agents                     Pinecone, agentes)      │
└─────────────────────────────────────────────────────────────┘
```

A regra de dependência é unidirecional: **camadas externas dependem das internas**, nunca o contrário.

---

## Mapa de arquivos por responsabilidade

| Pasta                                | Responsabilidade                                           |
|--------------------------------------|------------------------------------------------------------|
| `backend/app/core/`                  | Settings, DB session, logging — usados em qualquer camada  |
| `backend/app/domain/entities/`       | Entidades de negócio (Incident, IncidentAnalysis, Postmortem) |
| `backend/app/domain/value_objects/`  | Severity, Category, IncidentStatus                         |
| `backend/app/domain/repositories/`   | Interfaces abstratas (IncidentRepository, VectorMemory…)   |
| `backend/app/application/use_cases/` | Pipeline (`orchestrator.py`), métricas, export PDF         |
| `backend/app/application/dto/`       | DTOs Pydantic da camada de API                             |
| `backend/app/infrastructure/database/` | Modelos SQLAlchemy + mappers + repositórios concretos    |
| `backend/app/infrastructure/llm/`    | Cliente OpenAI + prompts                                   |
| `backend/app/infrastructure/vector/` | Cliente Pinecone                                           |
| `backend/app/infrastructure/agents/` | Os 5 agentes especializados                                |
| `backend/app/api/v1/`                | Rotas REST                                                 |
| `backend/app/seeds/`                 | Bootstrap com 50 incidentes históricos                     |

---

## Fluxo da requisição

```
HTTP POST /api/v1/incidents
        │
        ▼
   api/v1/incidents.py
        │
        ▼   (inject via Depends)
   application/use_cases/orchestrator.py::IncidentPipeline.run
        │
        ├──► IntakeAgent.run        (OpenAI chat, JSON mode)
        ├──► incidents.add          (SQLAlchemy)
        ├──► MemoryAgent.run        (Pinecone search)
        ├──► DiagnosticsAgent.run   (OpenAI chat com RAG context)
        ├──► ResolutionAgent.run    (OpenAI chat)
        ├──► analyses.add           (SQLAlchemy)
        ├──► PostmortemAgent.run    (OpenAI chat)
        ├──► postmortems.add        (SQLAlchemy)
        ├──► incidents.update       (status = resolved)
        └──► memory.upsert          (Pinecone)
        │
        ▼
   Response: IncidentDetail JSON
```

Todas as chamadas LLM têm:

- **Retry** com backoff exponencial (`tenacity`)
- **Timeout** implícito do SDK da OpenAI
- **Validação Pydantic** do JSON retornado
- **Log estruturado** (structlog)

---

## Decisões e trade-offs

### Por que JSON mode em vez de tool-use?

Tool-use dá um modelo mais flexível mas adiciona latência (várias trocas) e custo. Para uma pipeline determinística como esta, **um JSON estruturado por agente é mais barato, mais previsível e suficiente**. Se uma das etapas precisar de planejamento dinâmico (ex: o Diagnostics escolher entre 3 ferramentas), promovê-lo para tool-use é trivial — basta alterar `OpenAIClient.complete_json` para `responses.create` com tools.

### Por que Pinecone e não pgvector?

Decisão pragmática:

- **Pinecone serverless** tem zero ops e separação clara entre OLTP (Postgres) e vector store.
- Em escala (>10M vetores) Pinecone ganha em latência consistente.
- Trocar para `pgvector` é um `infrastructure/vector/pgvector_client.py` implementando `VectorMemory`. O resto do código não muda.

### Por que clean architecture (e não só um monólito FastAPI)?

A platafoma é, por natureza, multi-adaptador (LLM, vector, RDBMS, integrações externas). Sem fronteiras, em 6 meses qualquer mudança de modelo vira refactor de uma semana. A camada de domínio sendo livre de dependências infra significa:

- 100% testável sem mocks pesados
- Trocar OpenAI por Claude/Bedrock é um arquivo
- Adicionar suporte a outro vector DB é um arquivo

### Por que o orquestrador não é assíncrono (asyncio)?

A pipeline é **inerentemente sequencial** (Memory depende de Intake, Diagnostics depende de Memory, etc.). Não há paralelismo a explorar dentro de uma chamada. Manter síncrono simplifica:

- Sessões SQLAlchemy (sync engine)
- Stack trace claro em erro
- Onboarding mais rápido

Se quisermos processar **N incidentes em paralelo**, isso vira um Celery worker chamando `IncidentPipeline.run` — não muda nada na pipeline.

---

## Como adicionar um novo agente

1. Criar `backend/app/infrastructure/agents/<name>_agent.py` herdando de `Agent`
2. Definir o output como `AgentOutput` (Pydantic)
3. Definir o `system_prompt` em `infrastructure/llm/prompts.py`
4. Plugar no `IncidentPipeline` do `orchestrator.py`
5. Adicionar ao DTO de resposta se necessário

Tempo médio: ~30 minutos.

---

## Como trocar o LLM

1. Criar `infrastructure/llm/<provider>_client.py` implementando `complete_json`, `complete_text`, `embed`
2. Atualizar `api/deps.py::get_pipeline` para instanciar o novo cliente
3. Se as dimensões do embedding mudarem, atualizar `PINECONE_DIMENSION` e recriar o índice

---

## Diagramas

```
                 ┌────────────────────┐
                 │   Next.js (SSR)    │
                 │   App Router       │
                 └─────────┬──────────┘
                           │ HTTP/JSON
                 ┌─────────▼──────────┐
                 │   FastAPI v1       │
                 │   /api/v1/*        │
                 └─────────┬──────────┘
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌────────┐  ┌────────────┐  ┌──────────┐
        │Postgres│  │IncidentPipe│  │ Pinecone │
        └────────┘  │ + Agents   │  └──────────┘
                    └─────┬──────┘
                          │
                    ┌─────▼──────┐
                    │   OpenAI   │
                    └────────────┘
```
