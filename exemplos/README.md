# Exemplos da aula

Exemplos curtos, numerados na ordem em que aparecem. Rode da raiz do repo. Todo exemplo com LLM tem `--fake`, que roda offline e sem chave.

| # | Exemplo | Bloco da aula | Como rodar |
|---|---|---|---|
| 01 | [Tool ruim vs. boa](01-tool-ruim-vs-boa/) | Design de tools e context engineering | `uv run python exemplos/01-tool-ruim-vs-boa/comparar.py` |
| 02 | [Multiagente: code review](02-multiagente-code-review/) | Multiagente | `uv run python exemplos/02-multiagente-code-review/review.py --fake` |
| 03 | [Dual LLM](03-dual-llm/) | Defesa de segurança | `uv run python exemplos/03-dual-llm/dual_llm.py --fake` |
| 04 | [Evals](04-evals/) | Evals | `uv run python exemplos/04-evals/passk.py` e `run_evals.py` |

Modelo real (02 e 03): exporte `MODEL` e `OPENROUTER_API_KEY` no shell (`OPENAI_BASE_URL` é opcional, padrão `https://openrouter.ai/api/v1`). Chave nunca vai no código.
