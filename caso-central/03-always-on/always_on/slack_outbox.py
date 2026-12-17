"""Aprovação da 03: posta o pedido no "Slack" (um arquivo em outbox/) e não espera a resposta."""

from pathlib import Path

from core import Issue

MESSAGE = """\
*Agente de plantão* pede aprovação para abrir esta issue (run `{run_id}`):

> # {title}
>
{quoted_body}

Responder:
    uv run python caso-central/03-always-on/responder.py {run_id} aprovar{fake}
    uv run python caso-central/03-always-on/responder.py {run_id} negar "motivo"{fake}
"""


class SlackOutbox:
    def __init__(self, folder: Path, fake: bool) -> None:
        self.folder, self.fake = folder, fake

    def ask(self, run_id: str, issue: Issue) -> None:
        self.folder.mkdir(exist_ok=True)
        path = self.folder / f"{run_id}.md"
        quoted = "\n".join(f"> {line}" for line in issue.body.splitlines())
        path.write_text(MESSAGE.format(run_id=run_id, title=issue.title, quoted_body=quoted,
                                       fake=" --fake" if self.fake else ""))
        print(f"  [slack] pedido de aprovação postado em {self.folder.name}/{path.name}")
        return None  # a resposta chega depois, por responder.py
