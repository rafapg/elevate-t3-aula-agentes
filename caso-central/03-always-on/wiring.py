"""Composição da 03: as mesmas portas da 02, ligadas a outros adapters."""

from dataclasses import dataclass
from pathlib import Path

from adapters.fixtures import FixtureData  # da 02, igual
from adapters.local_issues import MarkdownIssues  # da 02, agora embrulhado com idempotência
from adapters.pydantic_ai_agent import PydanticAIInvestigator, model_from_env  # da 02, igual
from always_on.idempotent_issues import IdempotentIssues
from always_on.slack_outbox import SlackOutbox
from always_on.sqlite_store import SqliteStore
from core import RunState

HERE = Path(__file__).resolve().parent


@dataclass
class App:
    store: SqliteStore  # estado, deduplicação e chaves de idempotência
    agent: PydanticAIInvestigator
    approval: SlackOutbox


def build(fake: bool) -> App:
    if fake:
        from fake_model import fake_model  # o mesmo modelo roteirizado da 02
        model = fake_model()
    else:
        model = model_from_env()
    store = SqliteStore(HERE / "estado.db")
    issues = IdempotentIssues(MarkdownIssues(HERE / "issues"), store)
    agent = PydanticAIInvestigator(model, FixtureData(HERE.parent / "fixtures"), issues)
    return App(store=store, agent=agent, approval=SlackOutbox(HERE / "outbox", fake=fake))


def report(run: RunState) -> None:
    if run.turn.pending:
        # Por que gravar e terminar em vez de esperar: a resposta pode levar horas. Um processo
        # parado num input() segura memória e conexão, e morre no próximo deploy ou restart.
        # O estado gravado sobrevive a tudo isso e qualquer processo pode retomar a run.
        print(f"\n[run {run.run_id}] aguardando aprovação. Estado gravado em estado.db; o processo termina aqui.")
    else:
        print(f"\n[run {run.run_id}] resposta final:\n{run.turn.output}")
