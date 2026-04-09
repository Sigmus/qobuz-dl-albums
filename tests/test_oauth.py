from qobuz_dl_albums.oauth import parse_callback_query


def test_callback_result_captures_code_and_state():
    result = parse_callback_query("/callback?code=abc&state=xyz")
    assert result.code == "abc"
    assert result.state == "xyz"
