"""Analysis contracts. Registering a choice never connects to a provider."""
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol


class Status(StrEnum):
    NOT_CONFIGURED = "not_configured"
    READY = "ready"
    RUNNING = "running"
    WAITING = "waiting_for_result"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(frozen=True)
class Request:
    project_id: str
    source_id: str
    text: str
    prompt_version: str


@dataclass(frozen=True)
class Result:
    id: str
    source_id: str
    engine_id: str
    model: str
    prompt_version: str
    created_at: str
    status: Status
    summary: str | None
    is_test: bool


class Analyzer(Protocol):
    def analyze(self, request: Request) -> Result: ...


@dataclass(frozen=True)
class Engine:
    name: str
    adapter: Analyzer | None = None

    @property
    def status(self) -> Status:
        return Status.READY if self.adapter is not None else Status.NOT_CONFIGURED


ENGINES = {
    "rules": Engine("Rule-based"),
    "manual": Engine("Manual ChatGPT"),
    "codex": Engine("Codex"),
    "gemini": Engine("Gemini Free API"),
    "ollama": Engine("Ollama Local"),
    "account": Engine("ChatGPT Account"),
}
