"""Always-on, entrada 1: chegou um alerta. Investiga até precisar de um humano, grava o estado e termina.

    uv run python caso-central/03-always-on/disparar_alerta.py caso-central/03-always-on/alertas/checkout-timeout.json --fake
"""

import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "02-hexagonal"))  # core e adapter da 02, sem cópia

from always_on.file_trigger import FileTrigger  # noqa: E402
from app import drive  # noqa: E402  (o mesmo loop de fora da 02)
from core import Alert, EvidenceLedger, RunState  # noqa: E402
from wiring import build, report  # noqa: E402


def dedup_key(alert: Alert) -> str:
    # Chave de idempotência do evento: serviço + assinatura do erro + janela de 30 min.
    # O monitor repete o alerta enquanto o erro dura. Sem a chave, cada repetição vira uma
    # investigação nova (e uma conta nova). Janela fixa: simples, com borda em :00 e :30.
    t = alert.fired_at
    window = t.replace(minute=t.minute // 30 * 30, second=0, microsecond=0)
    return f"{alert.service}:{alert.signature}:{window:%Y-%m-%dT%H:%M}"


def main() -> None:
    paths = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not paths:
        sys.exit(__doc__)
    app = build(fake="--fake" in sys.argv)

    alert = FileTrigger(Path(paths[0])).read()
    run_id, key = uuid.uuid4().hex[:8], dedup_key(alert)
    if (previous := app.store.claim_event(key, run_id)) is not None:
        print(f"Alerta repetido ({key}): já tratado pela run {previous}. Ignorado.")
        return

    print(f"[run {run_id}] {alert.text}  (chave {key})")
    ledger = EvidenceLedger()
    run = RunState(run_id=run_id, alert=alert, ledger=ledger, turn=app.agent.start(run_id, alert, ledger))
    report(drive(run, app.agent, app.store, app.approval))


if __name__ == "__main__":
    main()
