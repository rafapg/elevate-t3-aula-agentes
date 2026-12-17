"""A tool de logs do jeito que sai na primeira versão: um SELECT * com JSON."""

import json

from dados import LOGS


def query_logs(service: str, start: str, end: str) -> str:
    """Devolve os logs do serviço na janela."""
    rows = [r for r in LOGS if r["service"] == service and start <= r["ts"] <= end]
    # Tudo cru: milhares de linhas INFO, todos os campos, inclusive o user_agent,
    # que é texto escrito por terceiros. E um serviço digitado errado vira "[]",
    # que o modelo lê como "não há erros".
    return json.dumps(rows, ensure_ascii=False)
