import pytest

from qobuz_dl_albums.oauth import parse_callback_query


def test_callback_result_captures_code_and_state():
    result = parse_callback_query("/callback?code=abc&state=xyz")
    assert result.code == "abc"
    assert result.state == "xyz"


def test_wait_for_callback_times_out():
    from qobuz_dl_albums.oauth import wait_for_callback

    with pytest.raises(TimeoutError):
        wait_for_callback(host="127.0.0.1", port=8765, timeout=0.01)


def test_open_browser_returns_url_when_launch_fails(monkeypatch):
    from qobuz_dl_albums.oauth import open_authorization_page

    monkeypatch.setattr("webbrowser.open", lambda *_args, **_kwargs: False)
    url = open_authorization_page("https://example.test/auth")
    assert url == "https://example.test/auth"
