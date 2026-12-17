"""Gatilho da 03: o alerta chega como JSON. No mundo real, o corpo de um webhook do monitor."""

from pathlib import Path

from core import Alert


class FileTrigger:
    def __init__(self, path: Path) -> None:
        self.path = path

    def read(self) -> Alert:
        return Alert.model_validate_json(self.path.read_text())
