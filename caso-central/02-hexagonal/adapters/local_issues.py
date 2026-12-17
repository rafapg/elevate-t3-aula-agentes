"""Issue tracker local: grava a issue como markdown. Em produção: GitHub, Jira, Linear."""

import re
from pathlib import Path

from core import Issue


class MarkdownIssues:
    def __init__(self, folder: Path) -> None:
        self.folder = folder

    def open(self, run_id: str, issue: Issue) -> str:
        self.folder.mkdir(exist_ok=True)
        slug = re.sub(r"[^a-z0-9]+", "-", issue.hypothesis.lower())[:40].strip("-")
        path = self.folder / f"{run_id}-{slug}.md"
        path.write_text(f"# {issue.title}\n\n{issue.body}\n")
        return f"{self.folder.name}/{path.name}"
