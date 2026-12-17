"""Modelos do domínio. Nenhum import de framework de agente aqui."""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field

EvidenceId = Annotated[str, Field(
    pattern=r"^(log|deploy|ci|inc):\S+$",
    description="ID de evidência devolvido por uma tool, ex.: deploy:v2.14.0",
)]


class NotFound(LookupError):
    """Consulta sem resultado. A mensagem é escrita para o modelo conseguir corrigir a chamada."""


class Alert(BaseModel):
    service: str
    signature: str  # ex.: "error_rate_high"
    text: str
    fired_at: datetime


class Evidence(BaseModel):
    id: EvidenceId
    source: str  # logs, deploy, ci, incidente
    summary: str  # uma linha, montada por código a partir dos dados
    detail: str = ""


# ---------- o que as tools devolvem ao modelo ----------

class LogSignature(BaseModel):
    """Logs agregados: uma linha por assinatura de erro, nunca o registro cru."""
    evidence_id: EvidenceId
    service: str
    level: str
    signature: str
    count: int
    first_seen: str
    last_seen: str

    def evidence(self) -> Evidence:
        return Evidence(id=self.evidence_id, source="logs", summary=(
            f'{self.count}x {self.level} "{self.signature}" em {self.service}, '
            f"de {self.first_seen} a {self.last_seen}"))


class Deploy(BaseModel):
    evidence_id: EvidenceId
    version: str
    service: str
    deployed_at: str
    author: str
    summary: str
    diff: str

    def evidence(self) -> Evidence:
        return Evidence(id=self.evidence_id, source="deploy", detail=self.diff, summary=(
            f"deploy {self.version} de {self.service} em {self.deployed_at} ({self.author}): {self.summary}"))


class CiRun(BaseModel):
    evidence_id: EvidenceId
    build: str
    version: str
    status: str
    skipped: list[str]

    def evidence(self) -> Evidence:
        return Evidence(id=self.evidence_id, source="ci", summary=(
            f"CI {self.build} da {self.version}: {self.status}; pulados: {'; '.join(self.skipped) or 'nenhum'}"))


class PastIncident(BaseModel):
    evidence_id: EvidenceId
    id: str
    date: str
    title: str
    root_cause: str

    def evidence(self) -> Evidence:
        return Evidence(id=self.evidence_id, source="incidente", summary=(
            f"{self.id} ({self.date}): {self.title}. Causa raiz: {self.root_cause}"))


class Runbook(BaseModel):
    service: str
    owner: str
    steps: list[str]


# ---------- a issue ----------

class IssueRequest(BaseModel):
    """O que o modelo pode pedir: uma hipótese curta e as evidências que a sustentam. Não há corpo livre."""
    hypothesis: str = Field(max_length=200, description="causa provável, em uma frase")
    evidence_ids: list[EvidenceId] = Field(min_length=2, description="IDs devolvidos pelas tools")


class Issue(BaseModel):
    hypothesis: str
    title: str
    body: str
