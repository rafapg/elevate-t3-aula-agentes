"""Gatilho da 02: o alerta vem da linha de comando."""

from datetime import datetime, timezone

from core import Alert

DEFAULT_TEXT = "Taxa de erro do checkout acima de 5% desde 14:05."


class CliTrigger:
    def __init__(self, args: list[str]) -> None:
        self.text = " ".join(args) or DEFAULT_TEXT

    def read(self) -> Alert:
        return Alert(service="checkout", signature="error_rate_high", text=self.text,
                     fired_at=datetime(2026, 12, 16, 14, 5, tzinfo=timezone.utc))
