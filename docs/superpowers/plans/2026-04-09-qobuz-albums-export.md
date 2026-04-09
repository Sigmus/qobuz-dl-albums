# Qobuz Albums Export Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a `uvx`-runnable Python CLI that performs a fresh Qobuz OAuth login each run, fetches every favorited album through pagination, and writes the full raw album payloads to `albums.json` by default.

**Architecture:** Use a small package under `src/` with clear boundaries between CLI orchestration, OAuth callback handling, API pagination, and JSON export. Keep the first version stateless by avoiding token persistence and focusing on one authenticated export workflow.

**Tech Stack:** Python 3.12+, `uv`, standard library HTTP server/browser/json modules, `httpx` for HTTP requests, `pytest` for tests.

---

## File Structure

Planned files and responsibilities:

- Create: `pyproject.toml`
  Defines the package metadata, runtime dependencies, pytest config, and console script for `uvx`.
- Create: `README.md`
  Documents installation, `uvx` usage, OAuth callback behavior, and JSON output.
- Create: `src/qobuz_dl_albums/__init__.py`
  Package marker and version export if needed.
- Create: `src/qobuz_dl_albums/cli.py`
  Parses CLI flags, coordinates the flow, and returns exit codes.
- Create: `src/qobuz_dl_albums/oauth.py`
  Builds the authorization URL, runs the local callback server, and exchanges the callback for authenticated state.
- Create: `src/qobuz_dl_albums/api.py`
  Performs authenticated album requests and loops through all pages.
- Create: `src/qobuz_dl_albums/export.py`
  Writes the full album payload list to JSON.
- Create: `src/qobuz_dl_albums/models.py`
  Optional typed containers for auth result, callback data, and page metadata.
- Create: `tests/test_cli.py`
  Covers default CLI behavior and output path handling.
- Create: `tests/test_oauth.py`
  Covers callback parsing, timeout behavior, and browser fallback.
- Create: `tests/test_api.py`
  Covers page iteration and terminal conditions.
- Create: `tests/test_export.py`
  Covers JSON serialization preserving the raw album payloads.

## Chunk 1: Project Skeleton And Packaging

### Task 1: Initialize package metadata

**Files:**
- Create: `pyproject.toml`
- Create: `src/qobuz_dl_albums/__init__.py`
- Test: `tests/test_cli.py`

- [ ] **Step 1: Write the failing packaging/CLI test**

```python
from qobuz_dl_albums.cli import build_parser


def test_parser_defaults_to_albums_json():
    parser = build_parser()
    args = parser.parse_args([])
    assert args.output == "albums.json"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_cli.py::test_parser_defaults_to_albums_json -v`
Expected: FAIL with import error or missing module error

- [ ] **Step 3: Write minimal package and parser scaffolding**

```python
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="albums.json")
    return parser
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_cli.py::test_parser_defaults_to_albums_json -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml src/qobuz_dl_albums/__init__.py src/qobuz_dl_albums/cli.py tests/test_cli.py
git commit -m "feat: scaffold uvx package entrypoint"
```

### Task 2: Add `uvx` entrypoint wiring

**Files:**
- Modify: `pyproject.toml`
- Modify: `src/qobuz_dl_albums/cli.py`
- Test: `tests/test_cli.py`

- [ ] **Step 1: Write the failing entrypoint behavior test**

```python
def test_parser_accepts_output_override():
    parser = build_parser()
    args = parser.parse_args(["--output", "custom.json"])
    assert args.output == "custom.json"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_cli.py::test_parser_accepts_output_override -v`
Expected: FAIL until the CLI accepts the override

- [ ] **Step 3: Add the console script and main function**

```toml
[project.scripts]
qobuz-dl-albums = "qobuz_dl_albums.cli:main"
```

```python
def main() -> int:
    parser = build_parser()
    parser.parse_args()
    return 0
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_cli.py::test_parser_accepts_output_override -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml src/qobuz_dl_albums/cli.py tests/test_cli.py
git commit -m "feat: add uvx console script"
```

## Chunk 2: OAuth Callback And Browser Flow

### Task 3: Verify upstream OAuth details before implementation

**Files:**
- Reference: `docs/superpowers/specs/2026-04-09-qobuz-albums-export-design.md`
- Create: `src/qobuz_dl_albums/models.py`
- Create: `tests/test_oauth.py`

- [ ] **Step 1: Inspect the upstream OAuth implementation**

Run: `git clone https://github.com/vitiko98/qobuz-dl /tmp/qobuz-dl-upstream && git -C /tmp/qobuz-dl-upstream fetch origin pull/331/head:pr-331 && git -C /tmp/qobuz-dl-upstream show pr-331 --stat`
Expected: local checkout available for reading the OAuth implementation details

- [ ] **Step 2: Write the failing callback parsing test**

```python
def test_callback_result_captures_code_and_state():
    result = parse_callback_query("/callback?code=abc&state=xyz")
    assert result.code == "abc"
    assert result.state == "xyz"
```

- [ ] **Step 3: Run test to verify it fails**

Run: `uv run pytest tests/test_oauth.py::test_callback_result_captures_code_and_state -v`
Expected: FAIL with missing function or module

- [ ] **Step 4: Add minimal callback model and parser**

```python
@dataclass
class CallbackResult:
    code: str
    state: str
```

- [ ] **Step 5: Run test to verify it passes**

Run: `uv run pytest tests/test_oauth.py::test_callback_result_captures_code_and_state -v`
Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add src/qobuz_dl_albums/models.py src/qobuz_dl_albums/oauth.py tests/test_oauth.py
git commit -m "feat: add oauth callback parsing"
```

### Task 4: Implement local callback server and timeout handling

**Files:**
- Modify: `src/qobuz_dl_albums/oauth.py`
- Modify: `tests/test_oauth.py`

- [ ] **Step 1: Write the failing timeout test**

```python
def test_wait_for_callback_times_out():
    with pytest.raises(TimeoutError):
        wait_for_callback(host="127.0.0.1", port=8765, timeout=0.01)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_oauth.py::test_wait_for_callback_times_out -v`
Expected: FAIL until timeout behavior exists

- [ ] **Step 3: Implement the temporary callback server**

```python
def wait_for_callback(host: str, port: int, timeout: float) -> CallbackResult:
    # start HTTPServer, block until result or timeout, then shutdown
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_oauth.py::test_wait_for_callback_times_out -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/qobuz_dl_albums/oauth.py tests/test_oauth.py
git commit -m "feat: add oauth callback server"
```

### Task 5: Implement browser launch fallback and auth URL generation

**Files:**
- Modify: `src/qobuz_dl_albums/oauth.py`
- Modify: `tests/test_oauth.py`

- [ ] **Step 1: Write the failing browser fallback test**

```python
def test_open_browser_returns_url_when_launch_fails(monkeypatch):
    monkeypatch.setattr("webbrowser.open", lambda *_args, **_kwargs: False)
    url = open_authorization_page("https://example.test/auth")
    assert url == "https://example.test/auth"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_oauth.py::test_open_browser_returns_url_when_launch_fails -v`
Expected: FAIL until fallback behavior exists

- [ ] **Step 3: Implement auth URL builder and browser fallback**

```python
def open_authorization_page(url: str) -> str | None:
    opened = webbrowser.open(url, new=1, autoraise=True)
    return None if opened else url
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_oauth.py::test_open_browser_returns_url_when_launch_fails -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/qobuz_dl_albums/oauth.py tests/test_oauth.py
git commit -m "feat: add oauth browser launch fallback"
```

## Chunk 3: Token Exchange And Album Pagination

### Task 6: Implement authenticated session exchange

**Files:**
- Modify: `src/qobuz_dl_albums/oauth.py`
- Modify: `src/qobuz_dl_albums/models.py`
- Modify: `tests/test_oauth.py`

- [ ] **Step 1: Write the failing token exchange test using mocked HTTP**

```python
def test_exchange_callback_for_session_returns_auth_context(httpx_mock):
    httpx_mock.add_response(json={"access_token": "token"})
    result = exchange_callback_for_session(...)
    assert result.access_token == "token"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_oauth.py::test_exchange_callback_for_session_returns_auth_context -v`
Expected: FAIL until exchange logic is implemented

- [ ] **Step 3: Implement the exchange request from verified upstream details**

```python
def exchange_callback_for_session(client: httpx.Client, callback: CallbackResult, ...) -> AuthSession:
    response = client.post(token_url, data=payload, headers=headers)
    response.raise_for_status()
    return AuthSession.from_response(response.json())
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_oauth.py::test_exchange_callback_for_session_returns_auth_context -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/qobuz_dl_albums/models.py src/qobuz_dl_albums/oauth.py tests/test_oauth.py
git commit -m "feat: exchange oauth callback for auth session"
```

### Task 7: Implement album pagination until completion

**Files:**
- Create: `src/qobuz_dl_albums/api.py`
- Create: `tests/test_api.py`

- [ ] **Step 1: Write the failing multi-page pagination test**

```python
def test_fetch_all_albums_collects_every_page(httpx_mock):
    httpx_mock.add_response(json={"albums": {"items": [{"id": 1}], "total": 3}})
    httpx_mock.add_response(json={"albums": {"items": [{"id": 2}, {"id": 3}], "total": 3}})
    albums = fetch_all_favorite_albums(...)
    assert [album["id"] for album in albums] == [1, 2, 3]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_api.py::test_fetch_all_albums_collects_every_page -v`
Expected: FAIL until pagination exists

- [ ] **Step 3: Implement the pagination loop**

```python
def fetch_all_favorite_albums(client: httpx.Client, session: AuthSession, page_size: int = 500) -> list[dict]:
    albums: list[dict] = []
    offset = 0
    total = None
    while total is None or offset < total:
        page = fetch_favorite_album_page(...)
        items = extract_album_items(page)
        if not items:
            break
        albums.extend(items)
        total = extract_total(page, len(albums))
        offset += len(items)
    return albums
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_api.py::test_fetch_all_albums_collects_every_page -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/qobuz_dl_albums/api.py tests/test_api.py
git commit -m "feat: paginate through all favorite albums"
```

### Task 8: Cover terminal pagination conditions

**Files:**
- Modify: `src/qobuz_dl_albums/api.py`
- Modify: `tests/test_api.py`

- [ ] **Step 1: Write the failing terminal-page tests**

```python
def test_fetch_all_albums_stops_on_empty_page(httpx_mock):
    ...

def test_fetch_all_albums_stops_when_total_reached(httpx_mock):
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_api.py -v`
Expected: FAIL in the new terminal-condition cases

- [ ] **Step 3: Tighten stop-condition logic**

```python
if not items:
    break
if total is not None and len(albums) >= total:
    break
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_api.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/qobuz_dl_albums/api.py tests/test_api.py
git commit -m "test: cover pagination stop conditions"
```

## Chunk 4: JSON Export And End-To-End CLI Orchestration

### Task 9: Implement JSON export preserving raw album payloads

**Files:**
- Create: `src/qobuz_dl_albums/export.py`
- Create: `tests/test_export.py`

- [ ] **Step 1: Write the failing export test**

```python
def test_write_albums_json_preserves_raw_payload(tmp_path):
    albums = [{"id": 1, "title": "A", "nested": {"x": 1}}]
    output = tmp_path / "albums.json"
    write_albums_json(output, albums)
    assert json.loads(output.read_text()) == albums
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_export.py::test_write_albums_json_preserves_raw_payload -v`
Expected: FAIL until export code exists

- [ ] **Step 3: Implement JSON writer**

```python
def write_albums_json(path: Path, albums: list[dict]) -> None:
    path.write_text(json.dumps(albums, indent=2, sort_keys=True) + "\n", encoding="utf-8")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_export.py::test_write_albums_json_preserves_raw_payload -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/qobuz_dl_albums/export.py tests/test_export.py
git commit -m "feat: write raw album payloads to json"
```

### Task 10: Orchestrate OAuth, pagination, and export in the CLI

**Files:**
- Modify: `src/qobuz_dl_albums/cli.py`
- Modify: `tests/test_cli.py`

- [ ] **Step 1: Write the failing orchestration test**

```python
def test_main_runs_export_flow(monkeypatch, tmp_path):
    monkeypatch.setattr("qobuz_dl_albums.cli.authenticate", lambda args: "session")
    monkeypatch.setattr("qobuz_dl_albums.cli.fetch_all_favorite_albums", lambda *_: [{"id": 1}])
    written = {}
    monkeypatch.setattr("qobuz_dl_albums.cli.write_albums_json", lambda path, albums: written.update({"path": path, "albums": albums}))
    exit_code = main(["--output", str(tmp_path / "albums.json")])
    assert exit_code == 0
    assert written["albums"] == [{"id": 1}]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_cli.py::test_main_runs_export_flow -v`
Expected: FAIL until the CLI orchestrates the flow

- [ ] **Step 3: Implement CLI orchestration**

```python
def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    session = authenticate(args)
    albums = fetch_all_favorite_albums(...)
    write_albums_json(Path(args.output), albums)
    return 0
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_cli.py::test_main_runs_export_flow -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/qobuz_dl_albums/cli.py tests/test_cli.py
git commit -m "feat: orchestrate album export cli"
```

### Task 11: Add user-facing error handling

**Files:**
- Modify: `src/qobuz_dl_albums/cli.py`
- Modify: `tests/test_cli.py`

- [ ] **Step 1: Write the failing error-path test**

```python
def test_main_returns_nonzero_on_auth_timeout(monkeypatch, capsys):
    monkeypatch.setattr("qobuz_dl_albums.cli.authenticate", lambda _args: (_ for _ in ()).throw(TimeoutError("oauth timeout")))
    exit_code = main([])
    captured = capsys.readouterr()
    assert exit_code == 1
    assert "oauth timeout" in captured.err
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_cli.py::test_main_returns_nonzero_on_auth_timeout -v`
Expected: FAIL until errors are mapped to exit code 1

- [ ] **Step 3: Add top-level exception handling**

```python
try:
    ...
except Exception as exc:
    print(str(exc), file=sys.stderr)
    return 1
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_cli.py::test_main_returns_nonzero_on_auth_timeout -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/qobuz_dl_albums/cli.py tests/test_cli.py
git commit -m "feat: add cli error handling"
```

## Chunk 5: Documentation And Verification

### Task 12: Document usage and live verification steps

**Files:**
- Create: `README.md`
- Modify: `pyproject.toml`

- [ ] **Step 1: Write the missing-docs checklist**

```text
- uvx invocation
- default output path
- localhost callback explanation
- manual browser fallback
```

- [ ] **Step 2: Add the README content**

```markdown
# qobuz-dl-albums

Run with:

```bash
uvx --from . qobuz-dl-albums
```
```

- [ ] **Step 3: Run the full test suite**

Run: `uv run pytest -v`
Expected: PASS for all unit tests

- [ ] **Step 4: Run a packaging smoke test**

Run: `uvx --from . qobuz-dl-albums --help`
Expected: usage text showing `--output`, `--host`, `--port`, and `--timeout`

- [ ] **Step 5: Commit**

```bash
git add README.md pyproject.toml
git commit -m "docs: add usage and verification guidance"
```

### Task 13: Manual OAuth validation against Qobuz

**Files:**
- Reference: `README.md`

- [ ] **Step 1: Run the live export manually**

Run: `uvx --from . qobuz-dl-albums`
Expected: browser opens Qobuz login, callback completes, and `albums.json` is created

- [ ] **Step 2: Validate JSON output shape**

Run: `jq 'length' albums.json`
Expected: a non-negative integer representing the number of albums

- [ ] **Step 3: Spot-check one album payload**

Run: `jq '.[0]' albums.json`
Expected: a full raw album object from Qobuz

- [ ] **Step 4: Commit final implementation state**

```bash
git add .
git commit -m "feat: export qobuz favorite albums via oauth"
```
