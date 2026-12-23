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

- All Pages sites of one owner share the same browser storage. Put the project name in every key, database and IDBFS mount path: see [web-portal.md](web-portal.md#shared-browser-storage).
- Keep saves in IndexedDB and flush after every write; do not rely on page unload.
- Always offer ZIP export and import, in a format the native builds accept. Browser storage can be cleared without warning.
- Back up the existing save before overwriting it.

## Page around the game

Whatever the page looks like: Play is an explicit click, which also unlocks audio; saves can be managed without starting the game; keyboard, touch and gamepad work at desktop and phone widths. Load the page script that defines `Module` before Emscripten's generated script.

A complete portal is available and optional: see [web-portal.md](web-portal.md).

## Paths

Pages serves from `/<repo>/`. Use relative URLs; root-relative ones work locally and break when published.
