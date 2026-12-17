"""Always-on, entrada 2: a resposta do humano (no mundo real, o webhook do botão do Slack).

    uv run python caso-central/03-always-on/responder.py <run_id> aprovar --fake
    uv run python caso-central/03-always-on/responder.py <run_id> negar "motivo" --fake
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "02-hexagonal"))  # core e adapter da 02, sem cópia

from app import drive  # noqa: E402  (o mesmo loop de fora da 02)
from core import Decision  # noqa: E402
from wiring import build, report  # noqa: E402


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) < 2 or args[1] not in ("aprovar", "negar"):
        sys.exit(__doc__)
    run_id, verb, reason = args[0], args[1], " ".join(args[2:])
    app = build(fake="--fake" in sys.argv)

    try:
        run = app.store.load(run_id)  # outro processo, talvez horas depois: tudo vem do estado gravado
    except KeyError as e:
        sys.exit(e.args[0])
    if not run.turn.pending:
        sys.exit(f"run {run_id} não tem aprovação pendente.")

    # O estado só é gravado quando a run para para esperar. Rodar este script duas vezes
    # (queda depois de abrir a issue, ou o Slack reentregando o clique) retoma do mesmo
    # ponto e chama open_issue de novo: a chave de idempotência evita a segunda issue.
    # Simplificação da aula: a decisão não fica gravada, então um "negar" seguido de "aprovar"
    # ainda abre a issue. Em produção, grave a decisão e recuse uma segunda resposta diferente.
    #
    # Aqui o checkpoint é manual e existe só no ponto de espera. Com muitos passos caros
    # (cada chamada ao modelo custa) ou esperas longas, é a hora de um motor de execução
    # durável (Temporal, DBOS): ele grava cada passo e retoma do último sem refazer nada.
    decision = Decision(approved=verb == "aprovar", reason=reason)
    run.turn = app.agent.resume(run, {p.call_id: decision for p in run.turn.pending})
    report(drive(run, app.agent, app.store, app.approval))


if __name__ == "__main__":
    main()
