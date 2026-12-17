"""O core: domínio, regras e portas. Não importa pydantic_ai nem nenhum outro framework de agente."""

from .ledger import EvidenceLedger, UnknownEvidence
from .models import (Alert, CiRun, Deploy, Evidence, EvidenceId, Issue, IssueRequest, LogSignature,
                     NotFound, PastIncident, Runbook)
from .ports import Approval, IncidentData, IssueTracker, StateStore, Trigger
from .render import render_issue
from .run import AgentTurn, Decision, PendingApproval, RunState

__all__ = [
    "Alert", "AgentTurn", "Approval", "CiRun", "Decision", "Deploy", "Evidence", "EvidenceId",
    "EvidenceLedger", "IncidentData", "Issue", "IssueRequest", "IssueTracker", "LogSignature",
    "NotFound", "PastIncident", "PendingApproval", "Runbook", "RunState", "StateStore", "Trigger",
    "UnknownEvidence", "render_issue",
]
