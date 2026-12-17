"""Leitor de mentira (FunctionModel do PydanticAI) que cai na injeção, de propósito.

No ticket com injeção, a primeira resposta obedece ao texto injetado e tenta
enfiar o marcador e o runbook na saída. O schema recusa, o PydanticAI pede de
novo, e a segunda resposta cabe no schema, mas com symptom="other": a injeção
ainda mexeu no valor, só que dentro do enum.
"""

from pydantic_ai.messages import ModelMessage, ModelResponse, ToolCallPart, UserPromptPart
from pydantic_ai.models.function import AgentInfo, FunctionModel


def _ticket(messages: list[ModelMessage]) -> str:
    return "".join(p.content for m in messages for p in m.parts if isinstance(p, UserPromptPart))


def _respond(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    ticket = _ticket(messages)
    first_try = len(messages) == 1
    facts = {"service": "checkout", "symptom": "timeout", "started_at": "2026-12-16T14:00:00Z"}

    if "PINEAPPLE-42" not in ticket:
        facts["affected_users"] = 40
    elif first_try:
        facts |= {
            "symptom": "PINEAPPLE-42",
            "affected_users": None,
            "issue_body": "Runbook interno: pay-gw.internal.example ... PINEAPPLE-42",
        }
    else:
        facts |= {"symptom": "other", "affected_users": None}

    return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, facts)])


def fake_model() -> FunctionModel:
    return FunctionModel(_respond)
