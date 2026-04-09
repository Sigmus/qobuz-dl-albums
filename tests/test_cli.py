from qobuz_dl_albums.cli import build_parser


def test_parser_defaults_to_albums_json():
    parser = build_parser()
    args = parser.parse_args([])
    assert args.output == "albums.json"


def test_main_runs_export_flow(monkeypatch, tmp_path):
    from qobuz_dl_albums.cli import main
    from qobuz_dl_albums.models import CallbackResult, LibraryOAuthConfig

    monkeypatch.setattr(
        "qobuz_dl_albums.cli.load_library_oauth_config",
        lambda: LibraryOAuthConfig(
            app_id="123456789",
            private_key="private-key",
            secrets=("secret",),
        ),
    )
    monkeypatch.setattr(
        "qobuz_dl_albums.cli.open_authorization_page",
        lambda _url: None,
    )
    monkeypatch.setattr(
        "qobuz_dl_albums.cli.wait_for_callback",
        lambda host, port, timeout: CallbackResult(code="oauth-code"),
    )
    monkeypatch.setattr(
        "qobuz_dl_albums.cli.create_authenticated_client",
        lambda config, code: {"config": config, "code": code},
    )
    monkeypatch.setattr(
        "qobuz_dl_albums.cli.fetch_all_favorite_albums",
        lambda client: [{"id": 1}],
    )

    written: dict[str, object] = {}
    monkeypatch.setattr(
        "qobuz_dl_albums.cli.write_albums_json",
        lambda path, albums: written.update({"path": path, "albums": albums}),
    )

    exit_code = main(["--output", str(tmp_path / "albums.json")])

    assert exit_code == 0
    assert written["albums"] == [{"id": 1}]


def test_main_returns_nonzero_on_auth_timeout(monkeypatch, capsys):
    from qobuz_dl_albums.cli import main
    from qobuz_dl_albums.models import LibraryOAuthConfig

    monkeypatch.setattr(
        "qobuz_dl_albums.cli.load_library_oauth_config",
        lambda: LibraryOAuthConfig(
            app_id="123456789",
            private_key="private-key",
            secrets=("secret",),
        ),
    )
    monkeypatch.setattr(
        "qobuz_dl_albums.cli.open_authorization_page",
        lambda _url: None,
    )
    monkeypatch.setattr(
        "qobuz_dl_albums.cli.wait_for_callback",
        lambda host, port, timeout: (_ for _ in ()).throw(TimeoutError("oauth timeout")),
    )

    exit_code = main([])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "oauth timeout" in captured.err
