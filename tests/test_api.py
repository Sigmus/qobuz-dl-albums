from types import SimpleNamespace


def test_fetch_all_albums_collects_every_page(monkeypatch):
    from qobuz_dl_albums.api import fetch_all_favorite_albums

    pages = [
        {"albums": {"items": [{"id": 1}], "total": 3}},
        {"albums": {"items": [{"id": 2}, {"id": 3}], "total": 3}},
    ]

    monkeypatch.setattr(
        "qobuz_dl_albums.api.fetch_favorite_album_page",
        lambda client, offset, limit: pages.pop(0),
    )

    albums = fetch_all_favorite_albums(SimpleNamespace())
    assert [album["id"] for album in albums] == [1, 2, 3]


def test_fetch_all_albums_stops_on_empty_page(monkeypatch):
    from qobuz_dl_albums.api import fetch_all_favorite_albums

    pages = [
        {"albums": {"items": [{"id": 1}], "total": 5}},
        {"albums": {"items": [], "total": 5}},
    ]

    monkeypatch.setattr(
        "qobuz_dl_albums.api.fetch_favorite_album_page",
        lambda client, offset, limit: pages.pop(0),
    )

    assert fetch_all_favorite_albums(SimpleNamespace()) == [{"id": 1}]
