# Qobuz Albums Export Design

## Goal

Build a small Python CLI that runs via `uvx`, authenticates with Qobuz through the browser-based OAuth workflow, fetches every album in the authenticated user's favorites library, and writes the full raw album payloads to `albums.json` by default.

## Scope

Included:
- Fresh OAuth authentication on every run
- Browser launch to the Qobuz authorization page
- Temporary local callback server on `127.0.0.1`
- Exchange of the OAuth callback data for authenticated API access
- Pagination until all favorite albums are collected
- Writing a single JSON file containing the complete album objects returned by the API
- A minimal CLI with a default output path and optional overrides

Excluded for the first version:
- Username/password CLI flags
- Token persistence across runs
- Refresh-token reuse
- Partial export recovery
- Exporting playlists, artists, tracks, or favorites other than albums
- Retries, backoff, or resumable downloads

## Recommended Approach

Implement a standalone Python package with a console entrypoint and a focused internal module layout:
- CLI module for argument parsing and top-level orchestration
- OAuth module for browser launch, callback capture, and token/session exchange
- Qobuz API module for album pagination
- Export module for JSON serialization

This keeps responsibilities narrow and makes the pagination logic testable without requiring real OAuth in unit tests.

## CLI Design

Primary command:

```bash
qobuz-dl-albums
```

Optional arguments:
- `--output PATH` to override the output file location, defaulting to `albums.json`
- `--host HOST` to override the callback bind host for local debugging, default `127.0.0.1`
- `--port PORT` to override the callback port, default `8765`
- `--timeout SECONDS` to control how long the tool waits for the OAuth redirect, default `180`

The first version keeps the CLI intentionally narrow. The script will print the authorization URL if automatic browser launch fails.

## Architecture

### Runtime Flow

1. Parse CLI arguments.
2. Start a short-lived local HTTP server to receive the OAuth callback.
3. Build the authorization URL and open it in the browser.
4. Wait for the OAuth redirect to arrive on the local server.
5. Exchange the returned authorization data for the authenticated state required by the Qobuz API.
6. Fetch the user's favorite albums page by page until the API indicates there are no more results.
7. Write the full album payload list to the requested JSON path.
8. Exit with status code `0` on success or non-zero on failure.

### Module Boundaries

- `src/qobuz_dl_albums/cli.py`
  Parses arguments, coordinates the workflow, maps exceptions to user-facing errors.
- `src/qobuz_dl_albums/oauth.py`
  Handles authorization URL creation, local callback capture, browser launch fallback, and token/session exchange.
- `src/qobuz_dl_albums/api.py`
  Encapsulates authenticated calls to the favorites albums endpoint and pagination.
- `src/qobuz_dl_albums/export.py`
  Serializes the album list as formatted JSON to disk.
- `src/qobuz_dl_albums/models.py`
  Holds small typed containers for auth and pagination state if needed.

This split keeps the network protocol and the pagination loop isolated from CLI concerns.

## OAuth Behavior

The tool should follow the browser OAuth workflow reflected in the referenced `qobuz-dl` pull request rather than using direct credentials. Because the first version intentionally reauthenticates on every run, there is no token cache on disk. The callback server can be implemented with Python's standard library HTTP server to avoid unnecessary dependencies.

If the browser cannot be opened, the tool must print the authorization URL and continue waiting for the callback so the user can open it manually.

## Album Fetching And Pagination

The exporter must fetch albums only. It should call the authenticated favorites-albums API repeatedly with the required paging parameters and continue until one of these terminal conditions is reached:
- the API returns zero album items for a page
- the accumulated item count reaches the API's reported total
- the API indicates there is no subsequent page

The implementation should normalize the stopping rule in one place so behavior remains correct even if the endpoint exposes both `offset`/`limit` and `total` metadata.

The output file should contain a single JSON array of album objects with no schema reduction. The tool will preserve the raw payload shape from the API response for each album entry.

## Error Handling

The tool should fail clearly and non-interactively:
- Browser launch failure: print the URL and continue
- OAuth timeout: exit non-zero with a timeout message
- Callback parsing failure: exit non-zero with a concise explanation
- Token exchange failure: exit non-zero with safe HTTP/API diagnostics
- Album fetch failure: exit non-zero and do not silently claim success
- JSON write failure: exit non-zero and include the output path

The first version should not write a partial success marker or auto-retry failed requests.

## Testing Strategy

Unit tests should cover:
- default CLI argument values
- callback request parsing and timeout behavior
- pagination across multiple pages
- correct stop condition when the last page is partial or empty
- preservation of raw album objects in the exported JSON
- browser-launch fallback messaging

Manual verification should cover the real OAuth browser flow against Qobuz because that behavior depends on external interaction and live credentials.

## Open Technical Risk

The exact OAuth exchange details and the final authenticated request headers/parameters depend on the upstream Qobuz implementation reflected in the referenced pull request. During implementation, the first task should verify those wire details from the upstream source before coding against assumptions.
