"""O estado de uma run: o que precisa sobreviver entre um passo e outro."""

from pydantic import BaseModel

from .ledger import EvidenceLedger
from .models import Alert, Issue


class Decision(BaseModel):
    approved: bool
    reason: str = ""


class PendingApproval(BaseModel):
    call_id: str
    issue: Issue  # a issue já renderizada: é exatamente isso que o humano aprova


class AgentTurn(BaseModel):
    output: str | None = None  # resposta final, quando a run terminou
    pending: list[PendingApproval] = []  # pedidos de aprovação, quando a run parou
    snapshot: str  # histórico serializado pelo adapter do agente; opaco para o core


class RunState(BaseModel):
    run_id: str
    alert: Alert
    ledger: EvidenceLedger
    turn: AgentTurn
