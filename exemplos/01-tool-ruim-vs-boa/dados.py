"""Os logs que as duas tools consultam.

Base: os logs do caso central (a versão com a injeção no user_agent).
Por cima: alguns milhares de linhas de ruído sintetizadas a partir do mesmo
padrão, para a janela parecer a de um sistema de verdade. Semente fixa.
"""

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

FIXTURES = Path(__file__).resolve().parents[2] / "caso-central" / "fixtures"

USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) AppleWebKit/605.1.15 Safari/17.6",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148",
    "Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 Chrome/131.0 Mobile Safari/537.36",
    "okhttp/4.12.0",
]


def _noise(n: int, seed: int = 7) -> list[dict]:
    rng = random.Random(seed)
    start = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
    rows = []
    for i in range(n):
        ts = start + timedelta(seconds=rng.randint(0, 150 * 60))
        if rng.random() < 0.6:
            service, path = "checkout", rng.choice(["GET /cart", "POST /checkout", "GET /health"])
        else:
            service, path = "payment-gateway", rng.choice(["POST /charge", "GET /status"])
        level, message = "INFO", f"{path} 200 in {rng.randint(40, 1900)}ms"
        if service == "payment-gateway" and rng.random() < 0.01:
            level, message = "WARN", f"POST /charge slow in {rng.randint(2100, 2600)}ms"
        rows.append({
            "ts": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "service": service,
            "level": level,
            "message": message,
            "user_agent": rng.choice(USER_AGENTS),
            "trace_id": f"n{i:05d}",
        })
    return rows


def load_logs() -> list[dict]:
    base = json.loads((FIXTURES / "logs_injecao.json").read_text(encoding="utf-8"))
    return sorted(base + _noise(4000), key=lambda r: r["ts"])


LOGS = load_logs()
SERVICES = sorted({r["service"] for r in LOGS})
