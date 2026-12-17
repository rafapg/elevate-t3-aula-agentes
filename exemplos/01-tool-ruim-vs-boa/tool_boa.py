"""A mesma tool, desenhada para quem vai ler a saída: um modelo com contexto finito.

1. Agrega: uma linha por assinatura de erro, com contagem e janela de tempo.
2. Dá a cada assinatura um evidence_id estável, para a conclusão citar.
3. Corta o que não ajuda a decidir, inclusive o user_agent: texto de terceiro fora do contexto.
4. Erra de forma acionável: diz o que estava errado e quais valores valem.
"""

import hashlib
import re
from collections import Counter
from datetime import datetime

from dados import LOGS, SERVICES

LEVELS = ["DEBUG", "INFO", "WARN", "ERROR"]


def _signature(message: str) -> str:
    # "POST /checkout 200 in 840ms" e "... in 910ms" são o mesmo evento.
    return re.sub(r" in \d+ms", " in <n>ms", message)


def _evidence_id(service: str, level: str, signature: str) -> str:
    digest = hashlib.sha1(f"{service}|{level}|{signature}".encode()).hexdigest()
    return f"LOG-{digest[:6]}"


def _is_iso(value: str) -> bool:
    try:
        datetime.fromisoformat(value)
        return True
    except ValueError:
        return False


def query_logs(service: str, start: str, end: str, min_level: str = "WARN") -> dict:
    """Resume os logs do serviço na janela [start, end], agrupados por assinatura.

    service: um de checkout, payment-gateway.
    start, end: ISO 8601 em UTC, ex.: 2026-12-16T14:00:00Z.
    min_level: nível mínimo detalhado (DEBUG, INFO, WARN, ERROR). Abaixo dele, só a contagem.
    """
    if service not in SERVICES:
        return {"error": f"serviço '{service}' não existe; válidos: {', '.join(SERVICES)}"}
    if not (_is_iso(start) and _is_iso(end)) or start > end:
        return {"error": "start e end devem ser ISO 8601 com start <= end, ex.: 2026-12-16T14:00:00Z"}
    if min_level not in LEVELS:
        return {"error": f"min_level '{min_level}' inválido; válidos: {', '.join(LEVELS)}"}

    rows = [r for r in LOGS if r["service"] == service and start <= r["ts"] <= end]
    detailed = [r for r in rows if LEVELS.index(r["level"]) >= LEVELS.index(min_level)]

    groups: dict[tuple[str, str], list[dict]] = {}
    for r in detailed:
        groups.setdefault((r["level"], _signature(r["message"])), []).append(r)

    signatures = [
        {
            "evidence_id": _evidence_id(service, level, sig),
            "level": level,
            "signature": sig,
            "count": len(items),
            "first_seen": items[0]["ts"],
            "last_seen": items[-1]["ts"],
            "sample_trace_ids": [r["trace_id"] for r in items[:2]],
        }
        for (level, sig), items in groups.items()
    ]
    signatures.sort(key=lambda s: s["count"], reverse=True)

    return {
        "service": service,
        "window": [start, end],
        "records": len(rows),
        "by_level": dict(Counter(r["level"] for r in rows)),
        "signatures": signatures,
    }
