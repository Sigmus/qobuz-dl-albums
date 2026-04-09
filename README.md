# qobuz-dl-albums

`qobuz-dl-albums` is a small `uvx`-runnable wrapper around the OAuth-enabled
`qobuz-dl` branch at
`https://github.com/paulborile/qobuz-dl/tree/bug/newauth`.

It opens the Qobuz OAuth flow in the browser, captures the callback locally,
uses the library to authenticate, fetches all favorited albums, and writes the
raw album payloads to JSON.

## Run

```bash
uvx --from . qobuz-dl-albums
```

By default the output is written to `albums.json`.

## Options

```bash
uvx --from . qobuz-dl-albums --output my-albums.json
uvx --from . qobuz-dl-albums --host 127.0.0.1 --port 8765 --timeout 180
```

## Notes

- This package intentionally depends on the fork branch that contains the
  OAuth changes and not the upstream `master` branch.
- Album pagination is handled by this wrapper because the library branch
  exposes the authenticated client but does not yet pass `offset` and `limit`
  through its favorites helper.
