from urllib.parse import parse_qs, urlparse

from qobuz_dl_albums.models import CallbackResult


def parse_callback_query(path: str) -> CallbackResult:
    parsed = urlparse(path)
    params = parse_qs(parsed.query)
    code = params.get("code", [params.get("code_autorisation", [""])[0]])[0]
    state = params.get("state", [None])[0]
    return CallbackResult(code=code, state=state)
