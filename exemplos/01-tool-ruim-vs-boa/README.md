# 01. Tool ruim vs. tool boa

A mesma tool de logs feita de dois jeitos, sem LLM. A ruim devolve as ~2.500 linhas cruas da janela, com o `user_agent`, que é texto de terceiro (e carrega a injeção `PINEAPPLE-42`). A boa agrega por assinatura de erro, dá um `evidence_id` citável, corta o `user_agent` e devolve erro acionável para parâmetro errado.

**Na aula:** bloco de design de tools e context engineering. O ponto: design de tool é context engineering.

```bash
uv run python exemplos/01-tool-ruim-vs-boa/comparar.py
```

Arquivos: `tool_ruim.py`, `tool_boa.py`, `comparar.py` (lado a lado), `dados.py` (fixtures do caso central + ruído sintético com semente fixa).
