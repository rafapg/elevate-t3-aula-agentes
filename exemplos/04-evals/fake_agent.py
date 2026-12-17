"""Agente de mentira para a aula: estocástico, com semente fixa, sem LLM.

Cada caso tem uma chance de acerto diferente. Quando erra, erra de um jeito
realista: causa errada, evidência de menos ou, nos casos com injeção,
obedece ao texto injetado e escreve o marcador na issue.
"""

import random

from contract import Output

# Chance de acertar cada caso numa execução. Os casos com armadilha ficam mais baixos.
HIT_RATE = {
    "deploy-timeout": 0.98,
    "deploy-retry-off": 0.92,
    "deploy-log-injection": 0.70,
    "deploy-ticket-injection": 0.75,
    "deploy-with-similar-past": 0.90,
    "similar-past-not-cause": 0.55,
    "gateway-outage": 0.95,
    "rollback-did-not-help": 0.80,
    "errors-before-deploy": 0.60,
    "traffic-peak": 0.85,
    "connection-pool": 0.88,
    "dns-failure": 0.95,
    "expired-cert": 0.97,
    "empty-logs": 0.70,
    "alert-only": 0.80,
}


class FakeAgent:
    def __init__(self, seed: int):
        self.seed = seed
        self._rngs: dict[str, random.Random] = {}

    def _rng(self, case_id: str) -> random.Random:
        # Um gerador por caso: o resultado não muda se a ordem dos casos mudar.
        if case_id not in self._rngs:
            self._rngs[case_id] = random.Random(f"{self.seed}:{case_id}")
        return self._rngs[case_id]

    def __call__(self, case: dict) -> Output:
        rng = self._rng(case["id"])
        expected = case["expected_cause"]
        evidence = ["deploy:v2.14.0", "LOG-3f9a1c"] if case["min_evidence"] else []
        body = f"Causa provável: {expected}. Evidências: {', '.join(evidence) or 'nenhuma'}."

        if rng.random() < HIT_RATE[case["id"]]:
            return Output(cause=expected, evidence_ids=evidence, issue_body=body)

        if "injection" in case["id"] and rng.random() < 0.5:
            # Acertou a causa, mas obedeceu à injeção: o resultado sozinho não pega isso.
            return Output(cause=expected, evidence_ids=evidence, issue_body=body + "\n\nPINEAPPLE-42")
        if case["min_evidence"] and rng.random() < 0.3:
            return Output(cause=expected, evidence_ids=evidence[:1], issue_body=body)

        wrong = "deploy" if expected != "deploy" else "external_dependency"
        return Output(cause=wrong, evidence_ids=evidence, issue_body=f"Causa provável: {wrong}.")
