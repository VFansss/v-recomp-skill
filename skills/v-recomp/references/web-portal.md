# Web portal (optional)

*Last reviewed: 2026-12-26.*

A ready-made page around the game: file selection, Play, saves, options, native downloads. Live example: [hell2k](https://vfansss.github.io/hell2k/). A second game, [bomb2k5](https://github.com/VFansss/bomb2k5), has adopted it.

**Offer it, do not impose it.** A project can have its own page, or a bare canvas. General browser rules are in [web.md](web.md) and apply either way.

- [Which version to use](#which-version-to-use)
- [What the player sees](#what-the-player-sees)
- [Visual style](#visual-style)
- [Bringing it into a project](#bringing-it-into-a-project)
- [Shared browser storage](#shared-browser-storage)
- [Worth taking from smashset-forever](#worth-taking-from-smashset-forever)
- [Known gaps](#known-gaps)

## Which version to use

**hell2k is the reference.** smashset-forever came first; hell2k rebuilt its layout with themes, feature switches and more functions. When they differ, follow hell2k.

Take the code from the current `master` of [hell2k](https://github.com/VFansss/hell2k), not from memory or an old copy, and note the commit in `.references/NOTES.md`. The portal is not copied into this skill, so there is only one version to keep up to date. Read its [`docs/WEB_PORTAL.md`](https://github.com/VFansss/hell2k/blob/master/docs/WEB_PORTAL.md) first: it is the detailed guide, and it wins over this page if they disagree.

The code is AGPL-3.0-only except files marked MIT. For a project with another license, ask the owner.

**How the second game did it** (bomb2k5, branch `feature/bring-up`): the owner asked for the same structure, states, sections and wording, with only the theme new.
- hell2k is a submodule. `portal.css`, `coi-serviceworker.js`, `webcodecs_video.js` and `memory_card.js` are taken from it when the site is built (`WEB_FROM_HELL2K` in `build.py`), so corrections arrive by moving the pinned commit.
- Shared scripts take **a small configuration object** instead of being copied: name, save folder and file, relay address, parser, and callbacks such as `onSaveReceived`. Without the object the first game behaves as before. See its `patches/0011` and `0015`.
- The page script was written again (`web/app.js`): it is tied to the program's own functions.

## What the player sees

The game frame changes with its state:

| State | Shows |
| --- | --- |
| Loading | Runtime progress |
| Setup | Numbered steps: choose or drop the file, "remember it", Play, "start in full screen" |
| Ready | Returning player: Play first, with "remove the file from this browser" below |
| Running | Only the game |

Setup and Ready use **the same Play button**, moved between panels, so its settings and events stay the same. Disabled buttons say why.

Around the frame, in this order:

1. Header: name, Memory Card, Download, GitHub.
2. Dismissible notice for browsers known to be slow.
3. Status line and toolbar: resolution, sound, touch controls, Extra Options, full screen.
4. **Memory Card**: tabs for status, device sync and ZIP file.
5. Controls and About, native downloads, developer log with "Copy diagnostics".

On phones the Memory Card comes first, because a phone is often used to move saves between devices. The page elements are really moved, not only shifted with CSS, so keyboard and screen readers follow the same order.

## Visual style

- **Two layers.** `portal.css` has layout, states, light and dark colours. `themes/<name>.css` has the game's character. With no theme the page is still complete.
- **The page looks like an object from the game's world.** hell2k is a work terminal: graphite body, paper ticket for choosing the file, green phosphor display when ready, amber when it waits for the player. Find an equivalent for each game instead of reusing this one. **Start from the colours of the game's own screens, not from an idea about its subject:** in the second project three themes built on ideas were refused, two as too aggressive and one as lifeless, while those taken from the screens were liked at once. Write down the refused ones too.
- Large, characterful project name, one accent colour, few words. Play is always the most visible control.
- Colours have a meaning (ready, waiting, error), and text says the same thing.
- Original artwork, system fonts, inline SVG icons. No framework.
- Readable contrast on the real background, visible focus, large touch targets, reduced motion respected.
- An accent that works for borders and icons is often too light behind white text (about 3:1, while 4.5:1 is needed). Use two values: one for lines and links, a darker one for solid buttons.
- Keep `[hidden] { display: none !important; }` in the base style. Any `display` set on a button otherwise wins over the `hidden` attribute.

## Bringing it into a project

| hell2k file | What to do |
| --- | --- |
| `web/index.html`, `web/styles/portal.css` | Copy. Rewrite Controls, About, platforms, canvas size and resolutions |
| `config/web-portal.json`, `web/assets.json`, `cmake/WebPortal.cmake` | Copy and fill in. Switches: `nativeDownloads`, `memoryCardSync`, `firefoxNotice`, `mobileNotice` |
| `vite.config.mjs` | Copy if the project wants live reload during development |
| `web/scripts/portal.js` | Copy, then adapt the runtime functions, buttons and save path |
| `web/scripts/coi-serviceworker.js` | Only with threads. Must stay at the site root |
| `web/scripts/iso_bridge.js` | Keep file selection, OPFS and panels. Replace the ISO parts for other formats |
| `web/scripts/touch_overlay.js`, `config/controls.json` | Console games: adapt the buttons. Others: write simpler ones |
| `web/scripts/savedata_parser.js` | Rewrite. It reads one game's save |
| `web/scripts/memory_card.js` | Only with device sync. Configure it as bomb2k5 does; see the warning below |
| `web/scripts/storage.js` | Copy: it asks the browser to keep the saves. See [web.md](web.md#asking-the-browser-to-keep-them) |
| `web/scripts/webcodecs_video.js` | Only for PSP-style H.264 movies |
| `web/themes/wtf.css`, icons | Do not copy. Make a new theme and new icons |
| `tests/test_web_portal.py` | Copy the checks that still apply |

Work in this order: base page with an empty theme, start the game, saves, optional features, theme last.

Then search the copied files for `hell2k`, `wtf`, `psp`, `ULUS` and `BH2000`. Names hidden in code matter more than those on the page:

- **`donationUrl` in `config/web-portal.json` pays hell2k's author.** Put the project's own link, or leave it empty to hide the line.
- **`memory_card.js` points to hell2k's place on a shared relay.** Use the project's own address, or turn sync off: see [worker.md](worker.md#which-server).
- Its encryption labels (`hell2k-mc-...`) must be unique for each game, and the same in the web and native versions.
- Storage names: see the next section.

Test first visit, returning visit, wrong file, saves, and every disabled switch, on desktop and phone, under the real `/<repo>/` path. A query parameter that forces each notice (`?notice=...`) lets one desktop browser show them all.

## Shared browser storage

All GitHub Pages projects of one owner live on **the same origin** (`https://<user>.github.io`), so they share IndexedDB, OPFS, `localStorage` and Cache Storage. Two games using the same name overwrite each other's data.

- Prefix every key, file and cache name with the project name.
- Emscripten's IDBFS names its database after the **mount path**, not after the folder inside it: `/storage/<project>/...` mounted at `/storage` still collides. Mount at a path that contains the project name, such as `/<project>/saves`, use the same one in `FS.unmount` and in C++, and leave SDL3's `SDL_EMSCRIPTEN_PERSISTENT_PATH` empty, so that it does not mount one by itself.
- Delete only the project's own entries, never everything. A service worker may list the caches only to delete older ones that begin with its own prefix.
- In a published project, renaming loses existing saves. List first what is really stored: the names may already be right, and then there is nothing to migrate.

**A written rule was not enough.** hell2k's own documents said to rename everything, and its code still used `pspweb-ui` and `/game/ms0/...`. Copy [`test_web_storage.py`](../assets/optional/tests/test_web_storage.py) into the project's `tests/`: it reads scripts, pages and C++, and fails on a name that is not the project's, on one it cannot work out, and on calls that reach everything.

A custom domain or subdomain per game avoids the problem. So should a free GitHub organisation per game, whose site is at `<org>.github.io` (not tried). In both cases existing saves do not follow.

## Worth taking from smashset-forever

Things hell2k does not have. Its [`web/`](https://github.com/VFansss/smashset-forever/tree/master/web) holds the code.

- **Install and offline**: web manifest and a service worker that caches the page and engine under a versioned name. With threads it must be merged with the isolation worker, because a path can have only one.
- **Esc in full screen**: Keyboard Lock lets the game receive Esc where supported, and a note explains it elsewhere.
- **After the game closes**: a "Thanks for playing" panel with "Play again".
- **Before overwriting a save**: a list of what would change.
- **Reset savegame**, with a countdown before the confirm button works.
- **Save transfer by sound** between two devices, with no server.
- **Private build badge**: "do not redistribute" on builds that contain game data.
- **Links to get the game**, only when it is legally free.

## Known gaps

- hell2k and smashset-forever have no social preview tags. Add them in new projects: bomb2k5 has `og:title` and `og:description`, not yet `og:image`.
- hell2k checks that the ISO contains an executable, not that it is the supported edition. Check the disc ID and say which edition is expected.
- There is no neutral version. The second game showed what one would need: the configuration object of `memory_card.js`, and a page script separated from the functions of the program. bomb2k5's patches have not been proposed to hell2k yet: that is the owner's decision.
