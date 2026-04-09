from qobuz_dl.qopy import Client

from qobuz_dl_albums.library import fetch_favorite_album_page


def fetch_all_favorite_albums(client: Client, page_size: int = 500) -> list[dict]:
    albums: list[dict] = []
    offset = 0
    total: int | None = None

    while total is None or offset < total:
        payload = fetch_favorite_album_page(client, offset=offset, limit=page_size)
        album_block = payload.get("albums", {})
        items = album_block.get("items", [])
        if not items:
            break

        albums.extend(items)
        total = album_block.get("total", len(albums))
        offset += len(items)

        if len(albums) >= total:
            break

    return albums
