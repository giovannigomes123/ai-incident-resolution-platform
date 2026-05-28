# Os 5 agentes

Cada agente vive em `backend/app/infrastructure/agents/`. Todos seguem o mesmo contrato:

- Um único `system_prompt` (em `infrastructure/llm/prompts.py`)
- Um único método `run(...)` com tipos claros
- Output como `pydantic.BaseModel` validado a partir do JSON do LLM
- Log estruturado de cada execução

A pipeline em `application/use_cases/orchestrator.py` os encadeia.

---

## 1. Intake Agent

**Responsabilidade.** Pega o texto bruto que o engenheiro de plantão digitou às 2h da manhã e devolve uma estrutura limpa: título reescrito, descrição normalizada, categoria, severidade, tags, sistemas afetados.

**Por que separado?** Porque categorização errada poisona o RAG. Se o Memory busca por "API failure" mas o incidente real era de fila, recupera contexto inútil. Garantir consistência de categoria/severidade vale uma chamada extra de LLM.

**Saída:**
```json
{
  "title": "Stripe webhook timing out at 504",
  "category": "webhook",
  "severity": "SEV1",
  "tags": ["stripe", "timeout"],
  "normalized_description": "...",
  "affected_systems": ["billing", "invoicing"]
}
```

**Temperatura:** 0.1 (queremos determinismo).

---

## 2. Memory Agent

**Responsabilidade.** Não usa LLM diretamente. Gera embedding (text-embedding-3-small) do incidente e consulta o Pinecone. Devolve top-K (default 5) incidentes históricos com score, root cause e resumo.

**Por que separado?** É a única etapa I/O-heavy. Isolá-lo permite:
- mockar facilmente em testes (`VectorMemory` é interface)
- futuramente, paralelizar com outras buscas (logs Datadog, runbooks no Notion, etc.)

**Saída:**
```json
{
  "similar": [
    {
      "incident_id": "uuid",
      "title": "...",
      "score": 0.91,
      "summary": "...",
      "severity": "SEV1",
      "category": "webhook",
      "root_cause": "..."
    }
  ]
}
```

Esses `root_cause` históricos viram contexto explícito do Diagnostics — é o coração do RAG.

---

## 3. Diagnostics Agent

**Responsabilidade.** Receber o incidente atual + o que o Memory trouxe e produzir uma hipótese de causa raiz, com:

- `root_cause` em 1-3 frases
- `confidence` em [0, 1] segundo uma rubrica explícita no system prompt
- `reasoning` citando IDs dos incidentes similares quando relevante
- `evidence` (bullets curtos)
- `timeline` provável

**Por que pedir confidence?** Porque sem ela o usuário não sabe se a sugestão é "veja isso aqui" ou "verifique antes de aplicar". A UI usa confidence para colorir o gauge e a borda do card de root cause.

**Calibração.** O system prompt dita a rubrica:

| Confidence | Significado                                  |
|-----------|----------------------------------------------|
| ≥ 0.85    | Forte match histórico + evidência clara      |
| 0.6–0.85  | Hipótese razoável, match parcial             |
| < 0.6     | Especulativa, recomenda investigação humana  |

---

## 4. Resolution Agent

**Responsabilidade.** Plano ordenado, executável. Cada passo:

- `kind`: `mitigation` (parar a hemorragia agora) ou `fix` (resolver permanentemente)
- `title`, `description`
- `owner` (role, não nome de pessoa)
- `estimate_minutes`
- `risk` (low/medium/high)

Também produz `rollback_plan` e `verification_steps`.

**Convenção do prompt:** mitigation **antes** de fix; reversível **antes** de risky.

---

## 5. Postmortem Agent

**Responsabilidade.** Compila o postmortem final em **dois formatos**:

- Estruturado (impact, detection, response, root_cause, lessons_learned, action_items)
- Markdown (`markdown`) pronto para colar em Confluence/Notion ou exportar como PDF

**Tom forçado pelo system prompt:** blameless, sem floreio, lições acionáveis (não platitudes).

---

## Resumo do contrato

| Agente       | Input principal                         | Output (campo-chave)            | Usa LLM? |
|--------------|------------------------------------------|---------------------------------|----------|
| Intake       | texto bruto                              | `category`, `severity`          | sim      |
| Memory       | incidente normalizado                    | `similar[]`                     | só embedding |
| Diagnostics  | incidente + memória                      | `root_cause`, `confidence`      | sim      |
| Resolution   | incidente + root_cause                   | `fixes[]`, `verification_steps` | sim      |
| Postmortem   | incidente + diagnostics + resolution     | `markdown`, `action_items[]`    | sim      |

---

## Como debugar um agente isoladamente

```python
from app.infrastructure.agents import IntakeAgent
from app.infrastructure.llm.openai_client import get_openai_client

agent = IntakeAgent(get_openai_client())
out = agent.run(
    raw_title="webhook broken",
    raw_description="stripe webhooks 504",
    reporter="test@example.com",
)
print(out.model_dump_json(indent=2))
```

Cada agente pode ser executado fora da pipeline. Útil para testar prompts.

---

## Como tunar um prompt

Edite o prompt em `backend/app/infrastructure/llm/prompts.py`. **Não** mexa nos agentes. Toda a "personalidade" do produto está concentrada nesse arquivo. Boas práticas:

- Especifique o schema JSON dentro do prompt (mesmo com JSON mode, ajuda o LLM)
- Liste regras como "Rules:" em bullets — modelos seguem bem
- Quando der instruções de calibração (confidence, severity), inclua a rubrica
