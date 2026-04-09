from dataclasses import dataclass


@dataclass(frozen=True)
class CallbackResult:
    code: str
    state: str | None = None
