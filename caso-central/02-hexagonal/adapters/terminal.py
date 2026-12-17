"""Aprovação da 02: pergunta no terminal, mostrando a issue exata que será aberta."""

from core import Decision, Issue


class TerminalApproval:
    def ask(self, run_id: str, issue: Issue) -> Decision:
        print(f"\n{'=' * 64}\nAPROVAÇÃO NECESSÁRIA (run {run_id}): esta é a issue que será aberta\n{'=' * 64}")
        print(f"# {issue.title}\n\n{issue.body}\n{'=' * 64}")
        try:
            if input("Abrir esta issue? [s/N] ").strip().lower() == "s":
                return Decision(approved=True)
            return Decision(approved=False, reason=input("Motivo (volta para o agente): ").strip())
        except EOFError:
            return Decision(approved=False, reason="sem resposta no terminal")
