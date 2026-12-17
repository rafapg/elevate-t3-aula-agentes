"""Code review com vários agentes: um por ângulo, em paralelo, e um verificador.

Por que aqui vale a pena ter vários agentes:
  - os ângulos são independentes (um não precisa do resultado do outro);
  - é só leitura: nenhum agente muda nada, então rodar em paralelo não conflita;
  - a métrica é cobertura, e contextos separados olham com menos viés;
  - o verificador corta falso positivo antes de chegar ao humano.

uv run python review.py --fake    # offline, modelos de teste do PydanticAI
uv run python review.py           # modelo real: MODEL e OPENROUTER_API_KEY no ambiente
"""

import argparse
import asyncio
import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel
from pydantic_ai import Agent

from modelo import real_model

FIXTURES = Path(__file__).resolve().parents[2] / "caso-central" / "fixtures"

ANGLES = {
    "correção": "O código faz o que o resumo do deploy promete? Valores, unidades, lógica.",
    "resiliência": "O que acontece quando a dependência fica lenta ou cai? Timeout, retry, backoff.",
    "configuração": "Config e flags: coerência entre código e yaml, valores perigosos em produção.",
    "testes": "O que mudou sem teste rodando? Considere os testes pulados no CI.",
}


class Finding(BaseModel):
    file: str
    title: str
    severity: Literal["alta", "média", "baixa"]
    evidence: str  # trecho literal da entrada que sustenta o achado


class Verdict(BaseModel):
    finding_id: str
    verdict: Literal["confirmado", "falso positivo"]
    reason: str


class Verification(BaseModel):
    verdicts: list[Verdict]


finder = Agent(
    output_type=list[Finding],
    instructions=(
        "Você revisa um diff por UM ângulo só, o informado. Aponte só o que a entrada sustenta "
        "e copie o trecho literal em evidence. Lista vazia é uma resposta válida."
    ),
)

verifier = Agent(
    output_type=Verification,
    instructions=(
        "Você verifica achados de code review. Para cada achado, confirme só se o trecho citado "
        "está na entrada e sustenta o problema. Caso contrário, marque falso positivo e diga por quê."
    ),
)


def review_input(version: str = "v2.14.0") -> str:
    deploy = next(d for d in json.loads((FIXTURES / "deploys.json").read_text()) if d["version"] == version)
    ci = next(c for c in json.loads((FIXTURES / "ci.json").read_text()) if c["version"] == version)
    skipped = "\n".join(f"- {t}" for t in ci["skipped"])
    return (
        f"Deploy {deploy['version']} ({deploy['service']}): {deploy['summary']}\n\n"
        f"Diff:\n{deploy['diff']}\n\nTestes pulados no CI ({ci['build']}):\n{skipped}"
    )


async def review(entrada: str, model) -> None:
    # A decomposição é decidida AQUI, pelo código: um finder por ângulo, todos em paralelo.
    # Nenhum LLM supervisor escolhe quem roda nem em que ordem. É um workflow com agentes dentro.
    runs = await asyncio.gather(
        *(finder.run(f"Ângulo: {angle}\nFoco: {focus}\n\n{entrada}", model=model) for angle, focus in ANGLES.items())
    )

    findings: dict[str, Finding] = {}
    for angle, run in zip(ANGLES, runs):
        print(f"\n[{angle}] {len(run.output)} achado(s)")
        for i, f in enumerate(run.output, 1):
            fid = f"{angle[:4]}-{i}"  # o código dá o ID, não o modelo: casar veredito com achado fica trivial
            findings[fid] = f
            print(f"  {fid}  ({f.severity}) {f.title}")

    listing = json.dumps({fid: f.model_dump() for fid, f in findings.items()}, ensure_ascii=False, indent=1)
    check = await verifier.run(f"{entrada}\n\nAchados:\n{listing}", model=model)

    print("\n[verificador]")
    verdicts = {v.finding_id: v for v in check.output.verdicts}
    for fid in findings:
        v = verdicts.get(fid)
        print(f"  {fid}  {v.verdict if v else 'sem veredito':<15} {v.reason if v else ''}")

    confirmed = [fid for fid, v in verdicts.items() if fid in findings and v.verdict == "confirmado"]
    print(f"\nResultado: {len(confirmed)} de {len(findings)} achados confirmados")
    for fid in confirmed:
        print(f"  ({findings[fid].severity}) {findings[fid].title}")

    requests = sum(r.usage.requests for r in [*runs, check])
    print(f"\nCusto: {len(ANGLES)} ângulos + 1 verificador = {len(ANGLES) + 1} execuções; {requests} chamadas ao modelo")
    print("(com modelo real, retries de validação podem passar de N+1)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fake", action="store_true", help="roda offline, sem chave")
    args = parser.parse_args()

    if args.fake:
        from fake import fake_model

        model = fake_model()
    else:
        model = real_model()

    entrada = review_input()
    print(entrada.split("\n")[0])
    asyncio.run(review(entrada, model))
