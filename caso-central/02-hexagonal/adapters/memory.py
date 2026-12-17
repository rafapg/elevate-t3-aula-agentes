"""Estado da 02: um dict em memória. Serializa mesmo assim, para provar que a run cabe num texto."""

from core import RunState


class MemoryState:
    def __init__(self) -> None:
        self._runs: dict[str, str] = {}

    def save(self, run: RunState) -> None:
        self._runs[run.run_id] = run.model_dump_json()

    def load(self, run_id: str) -> RunState:
        return RunState.model_validate_json(self._runs[run_id])
