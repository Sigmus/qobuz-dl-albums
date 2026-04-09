from qobuz_dl_albums.cli import build_parser


def test_parser_defaults_to_albums_json():
    parser = build_parser()
    args = parser.parse_args([])
    assert args.output == "albums.json"
