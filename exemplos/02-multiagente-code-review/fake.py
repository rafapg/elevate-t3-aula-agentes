"""Modelo de mentira para rodar o review offline (FunctionModel do PydanticAI).

Responde como um modelo responderia: lê o prompt, devolve a saída estruturada
pela tool de output. Inclui dois falsos positivos de propósito, para o
verificador ter o que cortar.
"""

import json
import re

from pydantic_ai.messages import ModelMessage, ModelResponse, ToolCallPart, UserPromptPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

CANNED = {
    "correção": [
        {"file": "payments/client.py", "severity": "alta",
         "title": "TIMEOUT_MS caiu de 5000 para 2000 sem justificativa no resumo",
         "evidence": "+ TIMEOUT_MS = 2000"},
        {"file": "payments/client.py", "severity": "média",
         "title": "TIMEOUT_MS em ms passado onde o cliente espera segundos",
         "evidence": "TIMEOUT_MS = 2000"},
    ],
    "resiliência": [
        {"file": "payments/client.py", "severity": "alta",
         "title": "Retry removido: qualquer lentidão do gateway vira erro para o cliente",
         "evidence": "+ retry=None  # TODO: reativar depois do load test"},
    ],
    "configuração": [
        {"file": "config/payments.yaml", "severity": "média",
         "title": "retry.enabled: false no yaml repete a decisão do código em dois lugares",
         "evidence": "+ retry.enabled: false"},
    ],
    "testes": [
        {"file": "payments/client.py", "severity": "alta",
         "title": "O teste de resposta lenta do gateway está em quarentena: a mudança de timeout não tem teste rodando",
         "evidence": "test_payment_gateway_slow_response (flaky, quarentena desde 2026-11-30)"},
        {"file": "web/cart/summary.tsx", "severity": "baixa",
         "title": "Faltam testes para o resumo do carrinho",
         "evidence": "web/cart/summary.tsx"},
    ],
}

REFUTED = {
    "TIMEOUT_MS em ms passado onde o cliente espera segundos":
        "o diff não mostra a assinatura do cliente; a unidade 'ms' está no próprio nome",
    "Faltam testes para o resumo do carrinho":
        "summary.tsx é do deploy v2.13.4, não aparece nesta entrada",
}


def _prompt(messages: list[ModelMessage]) -> str:
    return "".join(p.content for p in messages[-1].parts if isinstance(p, UserPromptPart))


def _respond(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    prompt = _prompt(messages)
    output_tool = info.output_tools[0].name

    if "\nAchados:\n" in prompt:  # é o verificador
        findings = json.loads(prompt.split("\nAchados:\n", 1)[1])
        verdicts = [
            {"finding_id": fid, "verdict": "falso positivo", "reason": REFUTED[f["title"]]}
            if f["title"] in REFUTED
            else {"finding_id": fid, "verdict": "confirmado", "reason": "trecho citado está na entrada"}
            for fid, f in findings.items()
        ]
        return ModelResponse(parts=[ToolCallPart(output_tool, {"verdicts": verdicts})])

    angle = re.search(r"Ângulo: (\S+)", prompt).group(1)
    # Saída do tipo list[...] chega embrulhada em {"response": [...]} na tool de output.
    return ModelResponse(parts=[ToolCallPart(output_tool, {"response": CANNED[angle]})])


def fake_model() -> FunctionModel:
    return FunctionModel(_respond)
