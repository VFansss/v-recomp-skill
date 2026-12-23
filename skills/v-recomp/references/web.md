# Web build

The public site is a static page with the runtime and no game data. The player selects their file; it is read locally and never uploaded. Say so on the page.

## Reading the game

- Do not load a large disc image into WebAssembly memory. Read ranges on demand with `File.slice()`.
- Offer to remember the file in OPFS, make it a visible choice, and provide a way to clear it.
- Validate the edition before starting, and say which one is expected.

## Threads

`SharedArrayBuffer` needs COOP/COEP headers and a secure context.

| Choice | When |
| --- | --- |
| Single thread | Default for light games. Works on any static host with no tricks |
| Threads | When measurements need them. GitHub Pages cannot set headers, so a service worker adds them |

With threads, keep a working fallback such as `?threads=0`. The isolation service worker must be at the published root or its scope will not cover the page. `localhost` counts as secure; a LAN address does not, so testing from a phone needs HTTPS.

## Performance

- Measure on real devices, including Firefox and a mid-range phone. Hell2k needed a different default for Firefox.
- With pthreads, prefer a fixed memory size: growable shared memory slows access from JavaScript.
- A WebAssembly JIT can compile hot guest blocks at run time while the public bundle stays free of game code. See `src/jit/` in hell2k (MIT).
- Provide a "copy diagnostics" button: URL, browser, isolation state, frame timings, recent log.

## Saves

- Keep saves in IndexedDB and flush after every write; do not rely on page unload.
- Always offer ZIP export and import, in a format the native builds accept. Browser storage can be cleared without warning.
- Back up the existing save before overwriting it.

## Portal

One page with clear stages: loading, choose file, ready, running. Play is always an explicit click, which also unlocks audio. Save management works without the game loaded. Shared layout is separate from the per-game theme, and project identity and feature switches sit in one config file.

Use original artwork in the spirit of the game. Check keyboard, touch and gamepad, desktop and phone widths, visible focus and contrast.

Hell2k's `web/` and `docs/WEB_PORTAL.md` are the reference for reusing the portal. Load the portal script before Emscripten's generated script, so its `Module` configuration is seen.

## Paths

Pages serves from `/<repo>/`. Use relative URLs; root-relative ones work locally and break when published.
