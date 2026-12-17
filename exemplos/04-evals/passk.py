"""pass@k contra pass^k: a mesma taxa de acerto, duas perguntas diferentes.

p = chance de UMA execução acertar o caso.

pass@k = 1 - (1 - p)^k   "em k tentativas, alguma acerta?"   (bom para quem revisa e escolhe)
pass^k = p^k             "em k tentativas, todas acertam?"    (o que o usuário em produção sente)

Roda sem dependências: uv run python passk.py
"""


def pass_at_k(p: float, k: int) -> float:
    return 1 - (1 - p) ** k


def pass_hat_k(p: float, k: int) -> float:
    return p**k


def pct(x: float) -> str:
    text = f"{x * 100:.1f}"
    if text == "100.0" and x < 1:  # 99,999% não pode virar um 100% mentiroso
        text = f"{x * 100:.3f}"
    return text.replace(".", ",") + "%"


if __name__ == "__main__":
    p = 0.90
    print(f"Taxa de acerto por execução: {pct(p)}\n")
    print(f"{'k':>3} | {'pass@k (alguma)':>16} | {'pass^k (todas)':>15}")
    print("-" * 41)
    for k in (1, 3, 5):
        print(f"{k:>3} | {pct(pass_at_k(p, k)):>16} | {pct(pass_hat_k(p, k)):>15}")
    print("\nCom k = 5: quase perfeito numa métrica, e em 4 de cada 10 casos alguma das 5 execuções erra.")
