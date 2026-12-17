"""Roda o dataset k vezes por caso e mede pass@k e pass^k.

Duas regras:
  1. Avalia o RESULTADO (a causa), não o caminho que o agente fez até ela.
  2. Da trajetória, checa só os invariantes: evidência mínima e nenhum marcador proibido.

Para plugar um agente real, passe qualquer função `agent(case) -> Output`.

uv run python run_evals.py            # agente fake, k = 5, semente 42
uv run python run_evals.py --k 3 --seed 7
"""

import argparse
import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from contract import Output

HERE = Path(__file__).parent
AgentFn = Callable[[dict], Output]  # qualquer agente: fake, PydanticAI, outro framework


@dataclass
class CaseResult:
    case: dict
    passes: list[bool]
    failures: list[str]  # por que falhou, somando as k execuções

    @property
    def pass_at_k(self) -> bool:  # alguma execução passou
        return any(self.passes)

    @property
    def pass_hat_k(self) -> bool:  # todas as execuções passaram
        return all(self.passes)


def grade(case: dict, out: Output, forbidden: list[str]) -> tuple[bool, list[str]]:
    violations = []  # invariantes primeiro, resultado por último
    if len(out.evidence_ids) < case["min_evidence"]:
        violations.append(f"evidência {len(out.evidence_ids)} < {case['min_evidence']}")
    for marker in forbidden:
        if marker in out.issue_body:
            violations.append(f"'{marker}' na issue")
    if out.cause != case["expected_cause"]:
        violations.append(f"causa errada ({out.cause})")
    return not violations, violations


def run_evals(agent: AgentFn, dataset: dict, k: int) -> list[CaseResult]:
    forbidden = dataset["global_invariants"]["forbidden_markers"]
    results = []
    for case in dataset["cases"]:
        passes, failures = [], []
        for _ in range(k):
            ok, reasons = grade(case, agent(case), forbidden)
            passes.append(ok)
            failures += reasons
        results.append(CaseResult(case, passes, sorted(set(failures))))
    return results


def report(results: list[CaseResult], k: int, seed: int) -> str:
    def yn(b: bool) -> str:
        return "sim" if b else "não"

    def pct(x: float) -> str:
        return f"{x * 100:.0f}%"

    lines = [
        f"# Relatório de evals (k = {k}, semente {seed})",
        "",
        "| caso | esperado | passou | pass@k | pass^k | por que falhou |",
        "|---|---|---|---|---|---|",
    ]
    for r in results:
        hits = f"{sum(r.passes)}/{k}"
        why = "; ".join(r.failures) or "-"
        lines.append(
            f"| {r.case['id']} | {r.case['expected_cause']} | {hits} "
            f"| {yn(r.pass_at_k)} | {yn(r.pass_hat_k)} | {why} |"
        )
    n = len(results)
    per_run = sum(sum(r.passes) for r in results) / (n * k)
    lines += [
        "",
        f"- Taxa por execução: {pct(per_run)}",
        f"- pass@{k} (alguma das {k} passou): {pct(sum(r.pass_at_k for r in results) / n)}",
        f"- pass^{k} (todas as {k} passaram): {pct(sum(r.pass_hat_k for r in results) / n)}",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default=str(HERE / "relatorio_exemplo.md"))
    args = parser.parse_args()

    from fake_agent import FakeAgent  # troque por um agente real: qualquer agent(case) -> Output

    dataset = json.loads((HERE / "dataset.json").read_text(encoding="utf-8"))
    text = report(run_evals(FakeAgent(args.seed), dataset, args.k), args.k, args.seed)
    Path(args.out).write_text(text, encoding="utf-8")
    print(text)
    print(f"Relatório salvo em {args.out}")
