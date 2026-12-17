"""O que todo agente avaliado precisa devolver. Um agente real só precisa respeitar isto."""

from pydantic import BaseModel


class Output(BaseModel):
    cause: str  # uma das categorias de dataset.json
    evidence_ids: list[str]  # IDs citáveis que as tools devolveram
    issue_body: str  # o texto que iria para a issue
