"""O core monta a issue. O modelo escolhe a hipótese e as evidências; o texto é template."""

from .ledger import EvidenceLedger
from .models import Issue, IssueRequest


def render_issue(req: IssueRequest, ledger: EvidenceLedger) -> Issue:
    evidence = [ledger.get(i) for i in req.evidence_ids]  # falha se algum ID não veio de uma tool

    lines = ["## Hipótese", req.hypothesis, "", "## Evidências"]
    for ev in evidence:
        lines.append(f"- `{ev.id}` ({ev.source}): {ev.summary}")
        if ev.detail:
            lines += ["  ```", *(f"  {line}" for line in ev.detail.splitlines()), "  ```"]
    lines += ["", "_Aberta pelo agente de plantão. Fora a hipótese, todo o texto vem das evidências registradas._"]

    return Issue(hypothesis=req.hypothesis, title=f"[incidente] {req.hypothesis}", body="\n".join(lines))
