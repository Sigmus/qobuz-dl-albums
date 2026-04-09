from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
from urllib.parse import urlencode
from urllib.parse import parse_qs, urlparse
import webbrowser

from qobuz_dl_albums.models import CallbackResult

AUTH_BASE_URL = "https://www.qobuz.com/signin/oauth"


def parse_callback_query(path: str) -> CallbackResult:
    parsed = urlparse(path)
    params = parse_qs(parsed.query)
    code = params.get("code", [params.get("code_autorisation", [""])[0]])[0]
    state = params.get("state", [None])[0]
    return CallbackResult(code=code, state=state)


def wait_for_callback(host: str, port: int, timeout: float) -> CallbackResult:
    result: dict[str, CallbackResult] = {}
    event = threading.Event()

    class OAuthHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            result["callback"] = parse_callback_query(self.path)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Authentication received. You can close this tab.")
            event.set()

        def log_message(self, format: str, *args: object) -> None:
            return

    server = HTTPServer((host, port), OAuthHandler)
    server.timeout = timeout
    try:
        while not event.is_set():
            server.handle_request()
            if not event.wait(timeout=timeout):
                raise TimeoutError(f"OAuth callback timed out after {timeout} seconds")
    finally:
        server.server_close()

    return result["callback"]


def build_authorization_url(app_id: str, redirect_url: str) -> str:
    return f"{AUTH_BASE_URL}?{urlencode({'ext_app_id': app_id, 'redirect_url': redirect_url})}"


def open_authorization_page(url: str) -> str | None:
    opened = webbrowser.open(url, new=1, autoraise=True)
    return None if opened else url
