"""IssueTracker com chave de idempotência: um retry não abre duas issues."""

import hashlib

from core import Issue, IssueTracker

from .sqlite_store import SqliteStore


class IdempotentIssues:
    def __init__(self, inner: IssueTracker, store: SqliteStore) -> None:
        self.inner, self.store = inner, store

    def open(self, run_id: str, issue: Issue) -> str:
        # Chave: run + hipótese. Se o processo cair depois de abrir a issue, ou o Slack
        # reentregar o clique, a run é retomada do último estado gravado e chama open_issue
        # de novo. A mesma chamada cai na mesma chave e devolve a issue que já existe.
        key = f"{run_id}:{hashlib.sha256(issue.hypothesis.encode()).hexdigest()[:12]}"
        if ref := self.store.issue_ref(key):
            print(f"  [idempotência] issue já aberta com a chave {key}: {ref}. Não abro outra.")
            return ref
        ref = self.inner.open(run_id, issue)
        # Ainda há uma janela entre abrir e gravar a chave. Num tracker real, mande a chave
        # junto (ex.: header Idempotency-Key ou um label buscável) para fechar essa janela.
        self.store.remember_issue(key, ref)
        return ref
