"""O adapter do agente: o único arquivo da aplicação que importa pydantic_ai.

O core vê só start() e resume(), que devolvem um AgentTurn (tipo do core).
Trocar de framework é reescrever este arquivo.
"""

import os
import sys
from dataclasses import dataclass

import pydantic_ai
from pydantic_ai import (Agent, DeferredToolRequests, DeferredToolResults, ModelMessagesTypeAdapter,
                         ModelRetry, RunContext, ToolDenied)
from pydantic_ai.models import Model
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.settings import ModelSettings

from core import (AgentTurn, Alert, CiRun, Decision, Deploy, EvidenceLedger, IncidentData, IssueRequest,
                  IssueTracker, LogSignature, NotFound, PastIncident, PendingApproval, Runbook, RunState,
                  UnknownEvidence, render_issue)

pydantic_ai.BANNER_ENABLED = False

INSTRUCTIONS = """\
Você é o agente de plantão do time de pagamentos. Investigue o alerta com as ferramentas.
Cada evidência tem um ID (log:..., deploy:..., ci:..., inc:...). Ao concluir, chame open_issue
com a causa provável em uma frase e os IDs das evidências que a sustentam (pelo menos dois).
A issue passa por aprovação humana. Se for negada, leia o motivo e não insista sem fato novo."""


@dataclass
class Deps:
    run_id: str
    data: IncidentData
    issues: IssueTracker
    ledger: EvidenceLedger


agent = Agent(
    output_type=[str, DeferredToolRequests],  # DeferredToolRequests: a run parou esperando aprovação
    deps_type=Deps,
    instructions=INSTRUCTIONS,
    retries=3,  # o padrão é 1: um ID errado do modelo já derrubaria a run
)


def _fetch(name: str, ledger: EvidenceLedger, fetch):
    """Chama a porta de dados, registra o que voltou no ledger e imprime o passo."""
    try:
        found = fetch()
    except NotFound as e:
        print(f"  [tool] {name}  ->  erro: {e}")
        raise ModelRetry(str(e)) from e  # erro acionável: o modelo corrige a chamada
    items = found if isinstance(found, list) else [found]
    print(f"  [tool] {name}  ->  {', '.join(i.evidence_id for i in items) or 'nada'}")
    ledger.record(items)
    return found


@agent.tool
def query_logs(ctx: RunContext[Deps], service: str, level: str | None = None) -> list[LogSignature]:
    """Logs do serviço agregados por assinatura de erro: contagem, primeiro e último horário."""
    return _fetch(f"query_logs({service!r}, {level!r})", ctx.deps.ledger,
                  lambda: ctx.deps.data.query_logs(service, level))


@agent.tool
def get_deploy_diff(ctx: RunContext[Deps], service: str) -> list[Deploy]:
    """Deploys recentes do serviço, com o diff."""
    return _fetch(f"get_deploy_diff({service!r})", ctx.deps.ledger, lambda: ctx.deps.data.deploys(service))


@agent.tool
def get_ci_run(ctx: RunContext[Deps], version: str) -> CiRun:
    """Resultado do CI de uma versão, incluindo os testes pulados."""
    return _fetch(f"get_ci_run({version!r})", ctx.deps.ledger, lambda: ctx.deps.data.ci_run(version))


@agent.tool
def search_past_incidents(ctx: RunContext[Deps], query: str) -> list[PastIncident]:
    """Incidentes passados que batem com as palavras-chave."""
    return _fetch(f"search_past_incidents({query!r})", ctx.deps.ledger,
                  lambda: ctx.deps.data.past_incidents(query))


@agent.tool
def read_runbook(ctx: RunContext[Deps], service: str) -> Runbook:
    """Passos do runbook do serviço."""
    try:
        book = ctx.deps.data.runbook(service)
    except NotFound as e:
        raise ModelRetry(str(e)) from e
    print(f"  [tool] read_runbook({service!r})  ->  {len(book.steps)} passos")
    return book


def _evidence_exists(ctx: RunContext[Deps], request: IssueRequest) -> None:
    # Roda antes da aprovação: o humano nunca vê uma issue com evidência inventada.
    try:
        render_issue(request, ctx.deps.ledger)
    except UnknownEvidence as e:
        raise ModelRetry(str(e)) from e


@agent.tool(requires_approval=True, args_validator=_evidence_exists)
def open_issue(ctx: RunContext[Deps], request: IssueRequest) -> str:
    """Abre a issue do incidente. Você escreve a hipótese e cita evidências; o texto é montado pelo sistema."""
    issue = render_issue(request, ctx.deps.ledger)
    ref = ctx.deps.issues.open(ctx.deps.run_id, issue)
    print(f"  [tool] open_issue  ->  {ref}")
    return f"issue aberta: {ref}"


class PydanticAIInvestigator:
    def __init__(self, model: Model, data: IncidentData, issues: IssueTracker) -> None:
        self.model, self.data, self.issues = model, data, issues

    def start(self, run_id: str, alert: Alert, ledger: EvidenceLedger) -> AgentTurn:
        prompt = f"{alert.text}\nServiço: {alert.service}. Disparado em {alert.fired_at:%Y-%m-%d %H:%M} UTC."
        result = agent.run_sync(prompt, model=self.model, deps=self._deps(run_id, ledger))
        return self._turn(result, ledger)

    def resume(self, run: RunState, decisions: dict[str, Decision]) -> AgentTurn:
        # A negação volta para o modelo como resultado da tool, com o motivo.
        answers = DeferredToolResults(approvals={
            call_id: True if d.approved else ToolDenied(f"Negado pelo humano: {d.reason or 'sem motivo'}")
            for call_id, d in decisions.items()
        })
        history = ModelMessagesTypeAdapter.validate_json(run.turn.snapshot)
        result = agent.run_sync(message_history=history, deferred_tool_results=answers,
                                model=self.model, deps=self._deps(run.run_id, run.ledger))
        return self._turn(result, run.ledger)

    def _deps(self, run_id: str, ledger: EvidenceLedger) -> Deps:
        return Deps(run_id=run_id, data=self.data, issues=self.issues, ledger=ledger)

    def _turn(self, result, ledger: EvidenceLedger) -> AgentTurn:
        snapshot = ModelMessagesTypeAdapter.dump_json(result.all_messages()).decode()
        if not isinstance(result.output, DeferredToolRequests):
            return AgentTurn(output=result.output, snapshot=snapshot)

        pending = []
        for call in result.output.approvals:
            request = IssueRequest.model_validate(result.output.validated_args[call.tool_call_id]["request"])
            pending.append(PendingApproval(call_id=call.tool_call_id, issue=render_issue(request, ledger)))
        return AgentTurn(pending=pending, snapshot=snapshot)


def model_from_env() -> Model:
    """Modelo real via OpenRouter (ou qualquer endpoint compatível com a API da OpenAI)."""
    name = os.environ.get("MODEL") or sys.exit("Defina MODEL (ex.: export MODEL=<modelo do OpenRouter>).")
    key = os.environ.get("OPENROUTER_API_KEY") or sys.exit("Defina OPENROUTER_API_KEY.")
    base_url = os.environ.get("OPENAI_BASE_URL", "https://openrouter.ai/api/v1")
    provider = OpenAIProvider(base_url=base_url, api_key=key)
    # Limite de tokens de resposta: sem ele, o pedido padrão é enorme e pode estourar o saldo da conta.
    return OpenAIChatModel(name, provider=provider, settings=ModelSettings(max_tokens=2000))
