"""As portas: o que o core precisa do mundo, sem saber quem atende."""

from typing import Protocol

from .models import Alert, CiRun, Deploy, Issue, LogSignature, PastIncident, Runbook
from .run import Decision, RunState


class IncidentData(Protocol):
    """Dados do incidente. Erros de consulta levantam NotFound com mensagem acionável."""

    def query_logs(self, service: str, level: str | None = None) -> list[LogSignature]: ...
    def deploys(self, service: str) -> list[Deploy]: ...
    def ci_run(self, version: str) -> CiRun: ...
    def past_incidents(self, query: str) -> list[PastIncident]: ...
    def runbook(self, service: str) -> Runbook: ...


class Trigger(Protocol):
    """De onde vem o alerta: linha de comando (02), arquivo ou webhook (03)."""

    def read(self) -> Alert: ...


class StateStore(Protocol):
    """Onde a run espera: memória (02) ou SQLite (03)."""

    def save(self, run: RunState) -> None: ...
    def load(self, run_id: str) -> RunState: ...


class Approval(Protocol):
    """Quem decide. Devolve a decisão na hora (terminal) ou None: a pergunta foi enviada e a resposta chega depois."""

    def ask(self, run_id: str, issue: Issue) -> Decision | None: ...


class IssueTracker(Protocol):
    """O único efeito no mundo: abrir a issue. Devolve uma referência (caminho, URL)."""

    def open(self, run_id: str, issue: Issue) -> str: ...
