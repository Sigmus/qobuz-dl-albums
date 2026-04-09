from dataclasses import dataclass


@dataclass(frozen=True)
class CallbackResult:
    code: str
    state: str | None = None


@dataclass(frozen=True)
class LibraryOAuthConfig:
    app_id: str
    private_key: str
    secrets: tuple[str, ...]
