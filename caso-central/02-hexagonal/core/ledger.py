"""Registro das evidências que tools devolveram de verdade nesta run."""

from typing import Protocol

from pydantic import BaseModel

from .models import Evidence, EvidenceId


class UnknownEvidence(KeyError):
    pass


class HasEvidence(Protocol):
    def evidence(self) -> Evidence: ...


class EvidenceLedger(BaseModel):
    """Só entra aqui o que uma tool devolveu. O modelo cita IDs; não consegue inventar um."""

    items: dict[EvidenceId, Evidence] = {}

    def record[T: HasEvidence](self, found: list[T]) -> list[T]:
        for item in found:
            ev = item.evidence()
            self.items[ev.id] = ev
        return found

    def get(self, evidence_id: EvidenceId) -> Evidence:
        if evidence_id not in self.items:
            valid = ", ".join(self.items) or "nenhuma ainda"
            raise UnknownEvidence(f"evidência '{evidence_id}' não existe nesta run; registradas: {valid}")
        return self.items[evidence_id]
