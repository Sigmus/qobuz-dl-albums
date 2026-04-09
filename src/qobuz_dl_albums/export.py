import json
from pathlib import Path


def write_albums_json(path: Path, albums: list[dict]) -> None:
    path.write_text(json.dumps(albums, indent=2) + "\n", encoding="utf-8")
