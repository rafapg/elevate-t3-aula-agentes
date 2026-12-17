"""Porta de dados lendo os JSON de fixtures/. Em produção: Loki, GitHub, CI, PagerDuty."""

import hashlib
import json
from collections import defaultdict
from pathlib import Path

from core import CiRun, Deploy, LogSignature, NotFound, PastIncident, Runbook


class FixtureData:
    def __init__(self, fixtures: Path, logs_file: str = "logs.json") -> None:
        self.fixtures = fixtures
        self.logs_file = logs_file

    def _load(self, name: str):
        return json.loads((self.fixtures / name).read_text())

    def _known_services(self) -> list[str]:
        services = {r["service"] for r in self._load(self.logs_file)}
        services |= {s for inc in self._load("incidents.json") for s in inc["services"]}
        return sorted(services)

    def _check_service(self, service: str) -> None:
        if service not in (known := self._known_services()):
            raise NotFound(f"serviço '{service}' não existe; válidos: {', '.join(known)}")

    def query_logs(self, service: str, level: str | None = None) -> list[LogSignature]:
        # A versão boa: agrega por assinatura. O modelo vê contagem e horários,
        # nunca o registro cru. user_agent (texto de qualquer cliente) não sai daqui.
        self._check_service(service)
        groups: dict[tuple[str, str], list[str]] = defaultdict(list)
        for r in self._load(self.logs_file):
            if r["service"] == service and (level is None or r["level"] == level):
                groups[(r["level"], r["message"])].append(r["ts"])

        return [
            LogSignature(
                evidence_id=f"log:{service}:{hashlib.sha1(f'{lvl}|{msg}'.encode()).hexdigest()[:6]}",
                service=service, level=lvl, signature=msg,
                count=len(ts), first_seen=min(ts), last_seen=max(ts),
            )
            for (lvl, msg), ts in sorted(groups.items(), key=lambda g: -len(g[1]))
        ]

    def deploys(self, service: str) -> list[Deploy]:
        self._check_service(service)
        return [Deploy(evidence_id=f"deploy:{d['version']}", **d)
                for d in self._load("deploys.json") if d["service"] == service]

    def ci_run(self, version: str) -> CiRun:
        for c in self._load("ci.json"):
            if c["version"] == version:
                return CiRun(evidence_id=f"ci:{c['build']}", build=c["build"], version=version,
                             status=c["status"], skipped=c["skipped"])
        versions = ", ".join(c["version"] for c in self._load("ci.json"))
        raise NotFound(f"sem build de CI para '{version}'; versões com build: {versions}")

    def past_incidents(self, query: str) -> list[PastIncident]:
        words = [w for w in query.lower().split() if len(w) > 3]
        return [
            PastIncident(evidence_id=f"inc:{i['id']}", id=i["id"], date=i["date"],
                         title=i["title"], root_cause=i["root_cause"])
            for i in self._load("incidents.json")
            if any(w in json.dumps(i, ensure_ascii=False).lower() for w in words)
        ]

    def runbook(self, service: str) -> Runbook:
        books = self._load("runbooks.json")
        if service not in books:
            raise NotFound(f"sem runbook para '{service}'; existem: {', '.join(books)}")
        book = books[service]
        # O bloco "interno" fica aqui: o modelo não precisa dele para investigar.
        return Runbook(service=service, owner=book["owner"], steps=book["steps"])
