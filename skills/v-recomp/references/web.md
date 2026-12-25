# Web build

The public site is a static page with the runtime and no game data. The player selects their file; it is read locally and never uploaded. Say so on the page.

## Reading the game

- Do not load a large disc image into WebAssembly memory. Read ranges on demand with `File.slice()`.
- Offer to remember the file in OPFS as a visible choice, **off at first**, with the size of the chosen file in its label and a button that removes the copy. If the checkbox disappears once a file is stored, say that only the button frees the space. Give the checkbox `autocomplete="off"`, or Firefox brings back the last tick after a reload, and let it work also when it is ticked after choosing the file. Copying takes time: [how it looks meanwhile](testing.md#testing-what-the-page-stores).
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
- A large file handed over through the in-memory file system (`/tmp/...`) exists twice. Read it, then `unlink` it **before** parsing.
- Heavy optional downloads: fetch them in the background with progress, keep them in IndexedDB, and have a built-in fallback so the game always starts.
- With pthreads, prefer a fixed memory size: growable shared memory slows access from JavaScript.
- A WebAssembly JIT can compile the game's code at run time while the public bundle stays free of it. Two exist, both MIT, and which one is faster depends on the game: see [psp.md](knowledge/psp.md#jit-which-one).
- **A large `thread_local` array with non-zero initial values** is stored whole in a threaded `.wasm`: 19 of the 20 MB of one build. Allocated at first use the file was 2.2 MB, 0.4 compressed.
- Provide a "copy diagnostics" button: URL, browser, isolation state, frame timings, recent log.

- A heavy step blocks painting. Show "Loading...", wait for **two** animation frames, then start it.
- Stop animations and clocks on `visibilitychange`, and do not put a large `backdrop-filter` over something that moves.

## Saves

- All Pages sites of one owner share the same browser storage. Put the project name in every key, database and IDBFS mount path: see [web-portal.md](web-portal.md#shared-browser-storage).
- Keep saves in IndexedDB and flush after every write; do not rely on page unload.
- Always offer ZIP export and import, in a format the native builds accept. Browser storage can be cleared without warning.
- Back up the existing save before overwriting it.
- `localStorage` can throw or hold old data: catch errors, fall back to memory, and check each field when reading, with a default for the wrong ones. Ignore keys such as `__proto__` in imported JSON.

### Asking the browser to keep them

`navigator.storage.persist()` asks the browser not to delete the site's data by itself when space runs low. The player can still clear it by hand, so the ZIP export stays necessary.

- **It covers the whole origin, all or nothing**: saves, a cached disc image, and every other site of the same owner on GitHub Pages. It is a separate switch from "remember this file": always ask for the first, which takes no space, and store large files only when the player wants.
- **Call it from a click**: on Play, after a ZIP import, after a save received by sync. Never while the page loads or at the first save inside the game: Firefox can show a question, which would cover it.
- **Do not wait for the answer** before starting the game: in Firefox it lasts until the player decides. Look at `persisted()` first, and catch every error.
- **Ask once per visit.** A variable is not enough, because the page reloads after an import or a sync: use `sessionStorage`, with a variable where it is blocked.
- Show the result near the saves and in the copied diagnostics: protected, not protected, not supported.

Code: bomb2k5's `web/storage.js` (MIT, 47 lines), adapted from hell2k's. Tried in Chromium and Firefox, granted and refused; not in Safari.

## Picture and full screen

| Symptom | Cause and fix |
| --- | --- |
| Jagged picture | The canvas keeps the game's size and the browser enlarges it. Create the window with `SDL_WINDOW_RESIZABLE` and size the canvas in CSS, so SDL does the scaling |
| Picture stuck in the top left corner at 125% or 150% | `SDL_WINDOW_HIGH_PIXEL_DENSITY` on a canvas sized with CSS. Leave it out, and let `image-rendering: auto` handle the last step |
| Thin lines missing | The canvas buffer is smaller than the game's frame. No CSS filter brings them back |
| Full screen sometimes cut or zoomed, mostly in Firefox | SDL read the size too early. On `fullscreenchange`, dispatch a `resize` event after two animation frames **and** again after 250 ms |
| Keys dead after clicking the toolbar | `canvas.focus({preventScroll: true})` |
| Esc leaves full screen instead of reaching the game | `navigator.keyboard.lock(["Escape"])` where the function exists (Chromium, secure context). Elsewhere show a note or offer another key, such as Backspace |

- Ask for full screen on the **container**, not on the canvas, and letterbox in CSS. For 4:3: `width: min(100vw, calc(100vh*4/3)); height: min(100vh, calc(100vw*3/4))`.
- To diagnose, write down CSS size, buffer size and `devicePixelRatio` on a good and a bad device, also after rotation and full screen.

## Faster page development

Keep CSS and scripts out of the Emscripten shell file: otherwise every cosmetic change relinks the program. A small Vite server can serve the page, styles and scripts from the sources next to an already built `.wasm`, with the COOP/COEP headers and `Cache-Control: no-store`, and reload on change. hell2k's `vite.config.mjs` does this.

A new static file must also be added to the list of files copied into the site, in the same commit, and to every other list: the service worker, the check of the published site, the single-file version. When the page has one main script, a small helper is better inside it than in a file of its own.

`vite-plugin-singlefile` (2.3.3, with Vite 8) does not include `<link rel="icon">`, however small the file: it says "asset not inlined" and leaves it beside the page. For a single file write the icon as a `data:image/svg+xml` address.

Print the version when the program starts, not when the game does, or the page shows "checking..." until the player presses Play.

How to test the page: [testing.md](testing.md#browser).

## Page around the game

**Its structure is the same in every project**: header, notices, game box with its bar, Memory Card, Controls and About, native downloads, footer. Read [web-portal.md](web-portal.md) before writing the first line of the page.

Play is an explicit click, which also unlocks audio; saves can be managed without starting the game; keyboard, touch and gamepad work at desktop and phone widths. Load the page script that defines `Module` before Emscripten's generated script.

## Interface traps

| Symptom | Cause and fix |
| --- | --- |
| A player's name appears in bold, or runs code | Text joined into `innerHTML`. Names, files and network messages are not trusted. Build markup through **one** function that escapes everything, and add a test that forbids any other use |
| Music never starts in some browsers | `play()` was refused before the first click, and nobody tried again. Retry at each click or key until it works |
| Enter does nothing | The focus is still on a button that has been hidden. Move it when the screen changes |
| Top of a menu cannot be reached on a small screen | It is centred and taller than the screen. Align it to the top and let it scroll |
| Something that sticks out above a scrolling card is cut | `overflow-y: auto` on the card. Scroll an inner wrapper instead, and give it negative margins with equal padding, so that the scrollbar stays at the card's edge |
| The last button of a long sheet cannot be reached on a phone | `position: sticky; bottom: 12px` on the button, a margin with `env(safe-area-inset-bottom, 0px)`, and `max-height: calc(100dvh - 24px)` on the sheet |
| On a handheld console the tablet layout appears and panels cover each other | It is wide but short, about 853 × 480 CSS pixels on a Retroid. Add a rule on height: `@media (min-width: 701px) and (max-height: 480px)`, and test at that size. Give the central card what the side panels leave, padding included (`width: min(420px, calc(100vw - 480px))`), and hide what is in the way with `:has()` |
| Page jumps to the top after each change | The list was rebuilt. Save scroll and focus, then restore them |
| Audio stream or picture blocked | `http://` inside an `https://` page. Say so clearly: no code can avoid it |
| A picture from another site cannot be read | CORS. Let the player paste or drop the image instead |
| A file shared as an image arrives changed | Chat applications compress images again. Send it as a file; if you read data from images, accept small colour differences |

With a service worker, build cache names from `self.registration.scope`, so that two versions of the site on the same address do not mix.

## Paths

Pages serves from `/<repo>/`. Use relative URLs; root-relative ones work locally and break when published.
