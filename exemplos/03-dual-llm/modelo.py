"""Modelo real via OpenRouter (API compatível com OpenAI). Chaves só pelo ambiente."""

import os
import sys

import pydantic_ai
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.settings import ModelSettings

# Sem o banner de primeira execução do PydanticAI no meio da aula (ele também dispara a checagem de versão).
pydantic_ai.BANNER_ENABLED = False


def real_model() -> OpenAIChatModel:
    name = os.environ.get("MODEL")
    key = os.environ.get("OPENROUTER_API_KEY")
    if not name or not key:
        sys.exit("Defina MODEL e OPENROUTER_API_KEY no ambiente, ou rode com --fake.")
    base_url = os.environ.get("OPENAI_BASE_URL", "https://openrouter.ai/api/v1")
    provider = OpenAIProvider(base_url=base_url, api_key=key)
    # Limite de tokens de resposta: sem ele, o pedido padrão é enorme e pode estourar o saldo da conta.
    return OpenAIChatModel(name, provider=provider, settings=ModelSettings(max_tokens=2000))
