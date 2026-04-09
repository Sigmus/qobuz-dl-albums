import json


def test_write_albums_json_preserves_raw_payload(tmp_path):
    from qobuz_dl_albums.export import write_albums_json

    albums = [{"id": 1, "title": "A", "nested": {"x": 1}}]
    output = tmp_path / "albums.json"

    write_albums_json(output, albums)

    assert json.loads(output.read_text()) == albums
