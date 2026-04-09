import argparse
from pathlib import Path
import socket
import sys

from qobuz_dl_albums.api import fetch_all_favorite_albums
from qobuz_dl_albums.export import write_albums_json
from qobuz_dl_albums.library import create_authenticated_client, load_library_oauth_config
from qobuz_dl_albums.oauth import (
    build_authorization_url,
    open_authorization_page,
    wait_for_callback,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="qobuz-dl-albums")
    parser.add_argument("--output", default="albums.json")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--timeout", type=float, default=180.0)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        port = args.port or _find_free_port(args.host)
        redirect_url = f"http://{args.host}:{port}"
        config = load_library_oauth_config()
        auth_url = build_authorization_url(config.app_id, redirect_url)
        fallback_url = open_authorization_page(auth_url)
        if fallback_url:
            print(f"Open this URL in your browser:\n{fallback_url}", file=sys.stderr)

        callback = wait_for_callback(args.host, port, args.timeout)
        client = create_authenticated_client(config, callback.code)
        albums = fetch_all_favorite_albums(client)
        write_albums_json(Path(args.output), albums)
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        return 1

    return 0


def _find_free_port(host: str) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, 0))
        return sock.getsockname()[1]
