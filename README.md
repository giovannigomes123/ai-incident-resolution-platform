<div align="center">

# 🛰️ AI Incident Resolution Platform

### *AI-assisted incident response with semantic memory, root-cause diagnostics, and automatic postmortems.*

<p>
  <img alt="status"   src="https://img.shields.io/badge/status-production--ready-22c55e?style=flat-square">
  <img alt="python"   src="https://img.shields.io/badge/python-3.11-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="fastapi"  src="https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white">
  <img alt="next.js"  src="https://img.shields.io/badge/Next.js-14-000000?style=flat-square&logo=next.js&logoColor=white">
  <img alt="postgres" src="https://img.shields.io/badge/PostgreSQL-16-336791?style=flat-square&logo=postgresql&logoColor=white">
  <img alt="openai"   src="https://img.shields.io/badge/OpenAI-gpt--4o--mini-412991?style=flat-square&logo=openai&logoColor=white">
  <img alt="pinecone" src="https://img.shields.io/badge/Pinecone-serverless-2E2E2E?style=flat-square">
  <img alt="docker"   src="https://img.shields.io/badge/Docker-compose-2496ED?style=flat-square&logo=docker&logoColor=white">
  <img alt="license"  src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

<p>
  <a href="#-demo">Demo</a> ·
  <a href="#-quick-start">Quick start</a> ·
  <a href="#-architecture">Architecture</a> ·
  <a href="#-the-5-agents">Agents</a> ·
  <a href="docs/architecture.md">Docs</a>
</p>

</div>

---

## 🎯 What it does

Engineering teams handle dozens of incidents per week: webhook timeouts, expired tokens, broken integrations, queue lag, mysterious 500s. The on-call engineer always starts from zero.

**AIRP changes that.** You paste the incident description and the platform runs a 5-agent AI pipeline that returns, in ~10 seconds:

| Step              | What you get                                             |
|-------------------|----------------------------------------------------------|
| 🧹 **Intake**      | Title rewritten, category, severity (SEV1–SEV4), tags    |
| 🧠 **Memory**      | Top-K similar past incidents (RAG over Pinecone)         |
| 🔬 **Diagnostics** | Root cause hypothesis with calibrated confidence score   |
| 🛠️ **Resolution**  | Ordered mitigation + fix plan with owners and estimates  |
| 📄 **Postmortem**  | Blameless Google-SRE-style postmortem in markdown + PDF  |

Everything persisted in PostgreSQL, vector memory in Pinecone, exposed via REST and a polished dark-mode dashboard.

---

## 📸 Demo

The fastest way to see the product is to run the stack locally — it boots in one command and ships with 50 seed incidents so the dashboard is alive from second zero.

```bash
docker compose up --build
```

Then open:

| Surface              | URL                                                  |
|----------------------|------------------------------------------------------|
| Dark dashboard       | http://localhost:3000                                |
| Incidents list       | http://localhost:3000/incidents                      |
| Executive analytics  | http://localhost:3000/analytics                      |
| Interactive API docs | http://localhost:8000/docs                           |

Hit **"+ New incident"**, paste an outage description, and watch the 5-agent pipeline produce categorization, root-cause hypothesis (with calibrated confidence), step-by-step resolution plan, similar past incidents (RAG), and a ready-to-ship postmortem in ~10 seconds.

---

## 🚀 Quick start

```bash
# 1. Clone
git clone https://github.com/<you>/ai-incident-resolution-platform.git
cd ai-incident-resolution-platform

# 2. Configure
cp .env.example .env
# edit .env — set OPENAI_API_KEY and PINECONE_API_KEY

# 3. Run
docker compose up --build
```

On first boot the system will:

1. Provision PostgreSQL and apply Alembic migrations
2. Boot the FastAPI backend on `:8000` (Swagger UI at `/docs`)
3. **Seed 50 realistic incidents** and index them in Pinecone
4. Boot the Next.js frontend on `:3000`
5. Optionally boot LangFlow on `:7860`

| Service     | URL                          |
|-------------|------------------------------|
| Frontend    | http://localhost:3000        |
| Backend API | http://localhost:8000/docs   |
| LangFlow    | http://localhost:7860        |

---

## 🧱 Tech stack

| Layer                | Choice                                                 | Why                                              |
|----------------------|--------------------------------------------------------|--------------------------------------------------|
| **Frontend**         | Next.js 14 (App Router) · TypeScript · Tailwind · Recharts · Lucide | SSR + great DX + first-class dark theming        |
| **Backend**          | FastAPI · Pydantic v2 · SQLAlchemy 2 · Alembic         | Fast, typed, mature ecosystem                    |
| **LLM**              | OpenAI `gpt-4o-mini` (JSON mode)                       | Cheap, fast, strong on structured outputs        |
| **Embeddings**       | `text-embedding-3-small` (1536 dim)                    | Best price/quality for generic semantic memory   |
| **Vector store**     | Pinecone serverless                                    | Zero-ops, strong latency, clean OLTP separation  |
| **RDBMS**            | PostgreSQL 16                                          | Boring is good                                   |
| **Orchestration UI** | LangFlow (optional)                                    | Visual exploration of the same pipeline          |
| **Infra**            | Docker · Docker Compose                                | One command to run the whole stack               |
| **Observability**    | structlog + request middleware                         | JSON logs in prod, pretty colored logs in dev    |

---

## 🏛️ Architecture

```
 ┌──────────────────┐     ┌────────────────────────┐     ┌────────────────┐
 │    Next.js UI    │ ──► │   FastAPI (REST API)   │ ──► │  Orchestrator  │
 │   (dark, SSR)    │     │  Clean Architecture    │     │   (5 agents)   │
 └──────────────────┘     └────────────┬───────────┘     └────────┬───────┘
                                       │                          │
                                ┌──────┴───────┐         ┌────────┴────────┐
                                │  PostgreSQL  │         │    Pinecone     │
                                │   (state)    │         │ (semantic mem.) │
                                └──────────────┘         └────────┬────────┘
                                                                  │
                                                          ┌───────┴───────┐
                                                          │  OpenAI API   │
                                                          └───────────────┘
```

The backend is structured in **four layers** following Clean Architecture:

```
api/          ─►  application/  ─►  domain/      ─►  infrastructure/
(REST)            (use cases)      (entities)        (SQLAlchemy, OpenAI, Pinecone)
```

The domain layer has **zero external dependencies**. Swapping OpenAI for Anthropic, or Pinecone for `pgvector`, is a single-file change. Full rationale in [docs/architecture.md](docs/architecture.md).

---

## 🤖 The 5 agents

Each agent has a single responsibility, an isolated system prompt, and a strict Pydantic-validated JSON output.

| Agent           | Input                                  | Output                                    |
|-----------------|----------------------------------------|-------------------------------------------|
| **Intake**      | Raw text from on-call                  | `category`, `severity`, normalized desc.  |
| **Memory**      | Normalized incident                    | `similar[]` — top-K from Pinecone (RAG)   |
| **Diagnostics** | Incident + historical context          | `root_cause`, `confidence`, `evidence[]`  |
| **Resolution**  | Incident + root cause                  | `fixes[]` (mitigation + fix), `verify[]`  |
| **Postmortem**  | Everything above                       | Markdown postmortem + structured fields   |

Full breakdown, prompts and calibration rubrics in [docs/agents.md](docs/agents.md).

---

## ✨ Features

- 🎨 **Dark, modern UI** inspired by Linear, Vercel and Cursor
- 📊 **Executive dashboard** with MTTR, severity distribution, top root causes
- ⏱️ **Per-incident timeline** generated by the AI with confidence gauge
- 🔁 **Re-analyze** any incident on demand
- 📄 **One-click PDF export** of the postmortem (reportlab)
- 🌱 **50 realistic seed incidents** to bootstrap the semantic memory
- 🔌 **REST API + OpenAPI** docs at `/docs`
- 🧪 **Domain unit tests** (pytest)
- 🐳 **One-command setup** via Docker Compose
- 🛡️ **Retry + structured logging** on every LLM call (`tenacity` + `structlog`)

---

## 🔌 API highlights

```http
POST   /api/v1/incidents                      # create + run full pipeline
GET    /api/v1/incidents                      # list with filters
GET    /api/v1/incidents/{id}                 # detail (incident + analysis + postmortem)
POST   /api/v1/incidents/{id}/reanalyze       # rerun the pipeline
GET    /api/v1/incidents/{id}/postmortem.pdf  # export PDF

GET    /api/v1/metrics/overview               # executive metrics
GET    /api/v1/metrics/top-causes             # most frequent root causes
GET    /api/v1/metrics/mttr                   # MTTR per severity
```

Interactive Swagger at `http://localhost:8000/docs`.

---

## 📂 Project structure

```
ai-incident-resolution-platform/
├── backend/
│   ├── app/
│   │   ├── core/                 config, db, logging
│   │   ├── domain/               entities + repository interfaces (Clean Arch)
│   │   ├── application/          use cases, DTOs, orchestrator
│   │   ├── infrastructure/       SQLAlchemy, OpenAI, Pinecone, agents
│   │   ├── api/v1/               REST routes
│   │   └── seeds/                50 realistic seed incidents
│   ├── alembic/                  migrations
│   └── tests/
├── frontend/
│   └── src/
│       ├── app/                  Next.js App Router (dashboard, incidents, …)
│       ├── components/           dark UI components
│       └── lib/                  typed API client + utils
├── langflow/flows/               exported orchestration flow
├── docs/                         architecture, agents, deploy, roadmap
├── scripts/                      bootstrap scripts
└── docker-compose.yml
```

---

## 🛣️ Roadmap

- **v1.1** — Slack `/airp` slash command + PagerDuty webhook
- **v1.2** — Executable runbooks via Temporal (resolution actions, not just text)
- **v1.3** — Multi-tenant + SSO (Auth0/Okta)
- **v1.4** — Human-in-the-loop feedback that retrains the RAG ranker
- **v2.0** — Proactive agent that opens incidents from Datadog/OpenSearch signals

Detailed plan in [docs/roadmap.md](docs/roadmap.md).

---

## 💰 Cost (per month, indicative)

Running for a team of 10 engineers generating ~200 incidents/month:

| Item                | Estimate     |
|---------------------|--------------|
| OpenAI gpt-4o-mini  | ~$0.20 total |
| OpenAI embeddings   | ~$0.01 total |
| Pinecone serverless | free tier    |
| Postgres (Fly small)| $5           |
| Backend container   | $5–10        |
| Frontend container  | $5           |
| **Total**           | **~$15–20**  |

---

## 📚 Documentation

- [Architecture](docs/architecture.md) — Clean Arch rationale, layers, trade-offs
- [Agents](docs/agents.md) — Prompts, schemas, calibration
- [Deploy](docs/deploy.md) — Fly.io, Render and AWS recipes
- [Roadmap](docs/roadmap.md) — v1.1 → v2.0

---

## 🛠️ Development

```bash
# rodar backend localmente (sem docker)
cd backend && uvicorn app.main:app --reload

# rodar testes
docker compose exec backend pytest

# rodar seed manualmente
docker compose exec backend python -m app.seeds.run

# nova migração
docker compose exec backend alembic revision --autogenerate -m "msg"
```

---

## 🤝 Contributing

PRs welcome. This is a portfolio / showcase project but improvements (new agents, additional vector backends, integrations) are very much in the spirit.

---

## 📄 License

MIT — see [LICENSE](LICENSE).

---

<div align="center">

Built with care to demonstrate **Clean Architecture**, **production-grade AI orchestration**, and **product-quality UX**.

If this was useful, ⭐ star the repo.

</div>
