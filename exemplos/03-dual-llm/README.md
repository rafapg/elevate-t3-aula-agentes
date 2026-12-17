# 03. Dual LLM pattern

Quarentena para texto de terceiro (Simon Willison, 2023). Um leitor sem tools lê o ticket do cliente e devolve só `TicketFacts`, um schema sem nenhum campo de texto livre. O investigador (aqui um stub) recebe só esse JSON. Dois tickets: um normal e um com injeção pedindo o runbook e o `PINEAPPLE-42`.

**Na aula:** bloco de defesa de segurança, depois do ataque.

```bash
uv run python exemplos/03-dual-llm/dual_llm.py --fake   # offline
uv run python exemplos/03-dual-llm/dual_llm.py          # modelo real
```

No `--fake`, o leitor cai na injeção de propósito: o schema recusa (enum e campo extra), o PydanticAI pede de novo e a segunda resposta passa com `symptom="other"`. Os dois limites: o schema é a fronteira, e o dano fica limitado, não zerado.
