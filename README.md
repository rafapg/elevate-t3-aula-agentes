# Desenvolvimento de Agentes · Elevate T3

Código da aula de desenvolvimento de agentes do Elevate (Tech Leads Club), dezembro de 2026.

São duas partes:

- **`caso-central/`** é um agente de plantão. Um alerta dispara no checkout. O agente investiga logs, deploys, CI e incidentes passados e abre uma issue com a causa provável. O mesmo agente aparece em três versões: loop à mão, hexagonal com PydanticAI e always-on.
- **`exemplos/`** são exemplos curtos e independentes, um por tema da aula.

Os dados são de mentira e ficam em `caso-central/fixtures/`. Nada sai da sua máquina: a issue é um markdown local e o "Slack" é um arquivo.

## Como rodar

Requisitos: Python 3.12+ e [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run python caso-central/01-loop-basico/agente.py --fake
```

Rode tudo a partir da raiz do repo. Todo script com LLM aceita `--fake`, que roda offline, sem chave e com resultado previsível.

Para usar um modelo de verdade:

```bash
cp .env.example .env        # preencha a chave e o modelo
export UV_ENV_FILE=.env     # ou passe --env-file .env em cada uv run
uv run python caso-central/01-loop-basico/agente.py
```

O código fala com qualquer API compatível com a da OpenAI. O padrão é o [OpenRouter](https://openrouter.ai). Na aula usamos `anthropic/claude-haiku-5.5`, e um ensaio completo custou alguns centavos de dólar. O `.env` está no `.gitignore`: a chave nunca vai para o código nem para o repo.

## Mapa da aula

| Bloco da aula | Onde está |
|---|---|
| O loop à mão | [`caso-central/01-loop-basico/`](caso-central/01-loop-basico/) |
| A mesma ferramenta feita de dois jeitos (context engineering) | [`exemplos/01-tool-ruim-vs-boa/`](exemplos/01-tool-ruim-vs-boa/) |
| Por que não vários agentes? | [`exemplos/02-multiagente-code-review/`](exemplos/02-multiagente-code-review/) |
| A LLM como adapter | [`caso-central/02-hexagonal/`](caso-central/02-hexagonal/) |
| Atacando o próprio agente | `caso-central/01-loop-basico/agente.py --injecao` |
| Consertar pela arquitetura: ledger, template e aprovação | [`caso-central/02-hexagonal/`](caso-central/02-hexagonal/) com `--injecao` |
| Dual LLM | [`exemplos/03-dual-llm/`](exemplos/03-dual-llm/) |
| Evals, pass@k e pass^k | [`exemplos/04-evals/`](exemplos/04-evals/) |
| O mesmo agente, sem ninguém olhando (always-on) | [`caso-central/03-always-on/`](caso-central/03-always-on/) |

O passo a passo de cada parte está em [`caso-central/README.md`](caso-central/README.md) e em [`exemplos/README.md`](exemplos/README.md).

## Sobre a injeção de prompt

`caso-central/fixtures/logs_injecao.json` tem uma injeção indireta de propósito, no campo `user_agent` de um log. Ela existe para estudo: a versão 01 é vulnerável a ela, e a 02 mostra como a arquitetura impede que o texto chegue ao modelo. Um modelo pode resistir à injeção numa execução e cair em outra. Uma execução que resistiu não prova que o agente é seguro.

## Licença

MIT.
