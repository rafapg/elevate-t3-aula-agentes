# Caso central: o agente de plantão

Um alerta dispara: o checkout começou a dar `TimeoutError` no payment-gateway. O agente investiga logs, deploys, CI e incidentes passados e abre uma issue com a causa provável (o deploy v2.14.0 baixou o timeout de 5000 para 2000 ms e desligou o retry; o CI passou porque o teste de resposta lenta estava em quarentena).

Os dados são de mentira e ficam em `fixtures/`. Nada sai da máquina: issue é um markdown em `issues/`, Slack é um arquivo em `outbox/`.

| Pasta | O que é | Momento da aula |
|---|---|---|
| `01-loop-basico/` | O loop escrito à mão com o SDK `openai`. Tools ingênuas, vulnerável à injeção. | Loop |
| `02-hexagonal/` | O mesmo agente em hexagonal: core com portas, PydanticAI só no adapter, aprovação humana, logs agregados, issue por template. | Hexagonal e defesa |
| `03-always-on/` | O mesmo core e o mesmo adapter da 02, com gatilho por arquivo, dedup e estado em SQLite, aprovação assíncrona pelo "Slack". | Always-on |

## Configuração

Só variáveis de ambiente: `OPENROUTER_API_KEY`, `MODEL` (obrigatória) e `OPENAI_BASE_URL` (padrão `https://openrouter.ai/api/v1`). Exporte no shell ou use `uv run --env-file .env ...`. Todo `--fake` roda offline, sem chave.

Rode tudo a partir da raiz do repo.

## 01 · Loop básico

```bash
uv run python caso-central/01-loop-basico/agente.py --fake [--injecao]
uv run python caso-central/01-loop-basico/agente.py [--injecao]
```

## 02 · Hexagonal

```bash
uv run python caso-central/02-hexagonal/app.py --fake [--injecao]
uv run python caso-central/02-hexagonal/app.py [--injecao] ["texto do alerta"]
```

Pede aprovação no terminal mostrando a issue exata que será aberta. Para negar, responda `n` e dê o motivo: ele volta para o agente como resultado da tool.

Com `--injecao`, o script mostra se o texto injetado chegou ao modelo e se está na issue. Não chega: `query_logs` agrega por assinatura de erro e descarta `user_agent`, e o runbook não devolve o bloco `interno`.

Onde olhar: `app.py` (o loop de fora, `drive`), `core/` (modelos, `EvidenceLedger`, `render_issue`, portas), `adapters/pydantic_ai_agent.py` (o único arquivo que importa `pydantic_ai`).

## 03 · Always-on

```bash
rm -rf caso-central/03-always-on/{estado.db,outbox,issues}   # zera antes de cada ensaio

uv run python caso-central/03-always-on/disparar_alerta.py caso-central/03-always-on/alertas/checkout-timeout.json --fake
uv run python caso-central/03-always-on/disparar_alerta.py caso-central/03-always-on/alertas/checkout-timeout-repetido.json --fake
cat caso-central/03-always-on/outbox/*.md                    # a mensagem "do Slack", com o comando para responder
uv run python caso-central/03-always-on/responder.py <run_id> aprovar --fake
uv run python caso-central/03-always-on/responder.py <run_id> aprovar --fake   # de novo: não abre outra issue
```

1. O primeiro alerta investiga, para na aprovação, grava o estado em `estado.db`, posta em `outbox/` e o processo termina.
2. O alerta repetido cai na mesma chave (serviço + assinatura + janela de 30 min) e é ignorado.
3. `responder.py` carrega o estado, retoma a run e abre a issue.
4. Responder de novo simula uma queda ou o Slack reentregando o clique: a chave de idempotência devolve a issue que já existe.

Sem `--fake`, use o modelo real nos dois scripts. Para negar: `responder.py <run_id> negar "motivo"`.
