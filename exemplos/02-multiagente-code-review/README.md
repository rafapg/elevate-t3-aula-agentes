# 02. Multiagente: code review

Code review do diff do v2.14.0 com um agente `finder` por ângulo (correção, resiliência, configuração, testes), rodando em paralelo com `asyncio.gather`, e um `verifier` que corta falsos positivos. A decomposição é decidida pelo código, não por um LLM supervisor: é um workflow com agentes dentro. No fim, imprime o custo (N ângulos + 1 verificador).

**Na aula:** bloco de multiagente, como o caso em que vários agentes compensam (ângulos independentes, só leitura, métrica de cobertura, verificador).

```bash
uv run python exemplos/02-multiagente-code-review/review.py --fake   # offline
uv run python exemplos/02-multiagente-code-review/review.py          # modelo real
```

Modelo real: `MODEL` e `OPENROUTER_API_KEY` no ambiente (`OPENAI_BASE_URL` opcional, padrão OpenRouter). O modelo precisa suportar tool calling. O `--fake` usa `FunctionModel` (`fake.py`) com dois falsos positivos plantados.
