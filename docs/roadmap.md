# Roadmap

## v1.0 (atual)

- Pipeline de 5 agentes (Intake, Memory, Diagnostics, Resolution, Postmortem)
- Memória vetorial via Pinecone
- Persistência em PostgreSQL
- UI Next.js dark + dashboard executivo
- Export de postmortem em PDF
- Seed com 50 incidentes históricos
- LangFlow para visualização do flow

## v1.1 — integrações de plantão

- [ ] `/airp` slash command no Slack — postar um incidente direto do canal
- [ ] PagerDuty webhook → cria incidente automaticamente
- [ ] Botão "Notify on Slack" exporta resumo + link para o canal de incidentes
- [ ] Integração com Linear/Jira para criar tickets a partir dos `action_items`

## v1.2 — runbooks executáveis

Hoje o `Resolution Agent` produz texto. Próximo passo: cada step pode ser uma **ação executável**.

- [ ] Runbooks como código (TypeScript ou Python) registrados no backend
- [ ] Agente Resolution propõe um runbook do catálogo (ex: `restart_consumer:billing-events`)
- [ ] Engine de execução (Temporal) roda o runbook após aprovação humana
- [ ] Audit log completo + rollback

## v1.3 — multi-tenant + SSO

- [ ] Workspaces isolados (uma instância de AIRP por empresa)
- [ ] SSO via Auth0 / Okta / Google Workspace
- [ ] Tenant-level Pinecone namespace
- [ ] Cobrança por seat

## v1.4 — feedback loop

A platafoma é mais útil quanto melhor for a memória. Vamos pedir feedback do humano:

- [ ] Botões 👍 / 👎 no root cause e no plano
- [ ] Engenheiro pode editar o postmortem; a edição volta como exemplo few-shot
- [ ] Re-rank do RAG considerando feedback histórico
- [ ] Dashboard de "confidence vs. accuracy" por categoria

## v2.0 — agente proativo

O salto: a IA **abre incidentes sozinha** quando detecta sinais.

- [ ] Conector Datadog/OpenSearch que stream métricas + logs
- [ ] Agente Watcher que classifica spikes/anomalias como potencial incidente
- [ ] Workflow: Watcher → propõe incidente → engenheiro confirma → pipeline normal
- [ ] Mais tarde: para incidentes com confidence ≥ 0.9 + runbook mapeado, **execução autônoma** com circuit-breaker

## Stretch goals

- Suporte a múltiplos LLMs (Anthropic, Bedrock, Vertex) com fallback
- Modo "war room": tela compartilhada em tempo real durante um SEV1
- Geração de relatório executivo semanal automático (manda no email do CTO)
- Sugestão de chaos experiments com base em incidentes recorrentes
