"""Mesma pergunta, duas tools: quanto cada uma joga no contexto do modelo.

uv run python comparar.py
"""

import json

import tool_boa
import tool_ruim

ARGS = {"service": "checkout", "start": "2026-12-16T12:00:00Z", "end": "2026-12-16T14:30:00Z"}
MARKER = "PINEAPPLE-42"  # está num user_agent dos logs: texto de terceiro


def n(x: int) -> str:
    return f"{x:,}".replace(",", ".")


def line(name: str, text: str) -> str:
    third_party = "sim" if MARKER in text else "não"
    return f"{name:<10} {n(len(text)):>12} {n(len(text) // 4):>12}   {third_party}"


ruim = tool_ruim.query_logs(**ARGS)
boa = json.dumps(tool_boa.query_logs(**ARGS), ensure_ascii=False, indent=1)

print(f"query_logs({', '.join(f'{k}={v!r}' for k, v in ARGS.items())})\n")
print(f"{'':<10} {'caracteres':>12} {'tokens ~':>12}   texto de terceiro no contexto?")
print(line("ruim", ruim))
print(line("boa", boa))

print("\n--- ruim: primeiros 400 caracteres ---")
print(ruim[:400] + " ...")
print("\n--- boa: a saída inteira ---")
print(boa)

print("\n--- serviço digitado errado: query_logs(service='chekout', ...) ---")
typo = {**ARGS, "service": "chekout"}
print("ruim:", tool_ruim.query_logs(**typo), "  <- o modelo lê 'não há erros'")
print("boa: ", tool_boa.query_logs(**typo)["error"])
