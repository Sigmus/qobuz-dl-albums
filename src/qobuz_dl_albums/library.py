import hashlib
import time

from qobuz_dl.bundle import Bundle
from qobuz_dl.qopy import Client

from qobuz_dl_albums.models import LibraryOAuthConfig


def load_library_oauth_config() -> LibraryOAuthConfig:
    bundle = Bundle()
    private_key = bundle.get_private_key()
    if not private_key:
        raise RuntimeError("Qobuz private_key not found in qobuz-dl bundle data")

    secrets = tuple(secret for secret in bundle.get_secrets().values() if secret)
    return LibraryOAuthConfig(
        app_id=str(bundle.get_app_id()),
        private_key=private_key,
        secrets=secrets,
    )


def create_authenticated_client(config: LibraryOAuthConfig, code: str) -> Client:
    client = Client(None, None, config.app_id, list(config.secrets), skip_auth=True)
    client.login_with_oauth_code(code, config.private_key)
    return client


def fetch_favorite_album_page(client: Client, offset: int, limit: int) -> dict:
    unix = time.time()
    request_sig = hashlib.md5(
        f"favoritegetUserFavorites{unix}{client.sec}".encode("utf-8")
    ).hexdigest()
    response = client.session.get(
        client.base + "favorite/getUserFavorites",
        params={
            "app_id": client.id,
            "user_auth_token": client.uat,
            "type": "albums",
            "offset": offset,
            "limit": limit,
            "request_ts": unix,
            "request_sig": request_sig,
        },
    )
    response.raise_for_status()
    return response.json()
