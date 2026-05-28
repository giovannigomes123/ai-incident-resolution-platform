# Deploy

A plataforma é Dockerizada e pode rodar em qualquer host que aceite containers.

## Receitas

### Fly.io (recomendado para começar)

```bash
# backend
cd backend
fly launch --no-deploy
fly secrets set OPENAI_API_KEY=... PINECONE_API_KEY=... SECRET_KEY=...
fly postgres create  # provisiona o Postgres gerenciado
fly postgres attach <db-name>
fly deploy

# frontend
cd ../frontend
fly launch --no-deploy
fly secrets set NEXT_PUBLIC_API_URL=https://<backend-app>.fly.dev
fly deploy
```

### Render

1. Conecte o repo
2. Crie 3 serviços:
   - **Postgres** (managed)
   - **Web Service** `backend/` — build = Dockerfile, port 8000
   - **Web Service** `frontend/` — build = Dockerfile, port 3000
3. Configure as env vars conforme `.env.example`

### AWS (ECS Fargate)

- Construa as imagens e suba para o ECR
- Defina dois services (backend, frontend), cada um com sua task definition
- Use RDS Postgres
- Pinecone permanece como serviço externo (sem VPC peering necessário)
- ALB → backend `:8000`, frontend `:3000`

## Variáveis críticas em produção

| Var                  | Notas                                             |
|----------------------|---------------------------------------------------|
| `SECRET_KEY`         | Gere via `openssl rand -hex 32`                    |
| `APP_ENV`            | `production` — ativa logs JSON                     |
| `RUN_SEED_ON_BOOT`   | `false` em prod (rodar manualmente uma única vez)  |
| `CORS_ORIGINS`       | URL do frontend                                    |
| `DATABASE_URL`       | Connection string da instância gerenciada          |
| `OPENAI_API_KEY`     | Secret manager, não em env file                    |
| `PINECONE_API_KEY`   | Secret manager                                     |

## Health checks

- `GET /health` → `{"status": "ok"}` (use para liveness/readiness)
- `GET /api/v1/metrics/overview` → integração com Datadog/Grafana

## Custos estimados (mensal)

| Item             | Estimativa                                  |
|------------------|---------------------------------------------|
| OpenAI gpt-4o-mini | ~$0.001 / incidente analisado             |
| OpenAI embeddings  | ~$0.00002 / incidente                     |
| Pinecone serverless | $0 base + ~$0.40/1M ops                 |
| Postgres (Fly small)| $5/mês                                   |
| Backend container   | $5-10/mês                                |
| Frontend container  | $5/mês                                   |

Para um time gerando 200 incidentes/mês: ~$25 totais.

## Observabilidade

O backend emite logs JSON estruturados via structlog quando `APP_ENV=production`. Plugue:

- **Datadog**: `dd-agent` no container ou via OTel sidecar
- **Grafana Loki**: ship via Vector/Promtail
- **Sentry**: já compatível, basta `pip install sentry-sdk` e configurar no `main.py`
