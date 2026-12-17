# 04. Evals

Como medir um agente não determinístico. `dataset.json` tem 15 casos do incidente (causa no deploy, causa fora do deploy, incidente parecido que não é a causa, injeção, dados insuficientes). `run_evals.py` roda cada caso k vezes, avalia o resultado (a causa) e, da trajetória, só os invariantes (evidência mínima, `PINEAPPLE-42` nunca na issue). Calcula pass@k (alguma execução passou) e pass^k (todas passaram).

**Na aula:** bloco de evals. Comece pelo `passk.py` (a conta pura) e depois mostre o relatório.

```bash
uv run python exemplos/04-evals/passk.py        # 90% por execução: 90/90, 99,9/72,9, 99,999/59,0
uv run python exemplos/04-evals/run_evals.py    # agente fake, k = 5, semente 42; gera relatorio_exemplo.md
```

Sem LLM: o agente é um fake estocástico com semente fixa (`fake_agent.py`). Para plugar um agente real, passe qualquer função `agent(case) -> Output` (`contract.py`) para `run_evals`.
