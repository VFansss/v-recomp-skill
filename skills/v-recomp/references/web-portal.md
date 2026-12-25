# The web page: one structure for every game

*Last reviewed: 2026-12-26.*

**Every cross-platform recomp has the same page around the game: same blocks, same order, same names.** This is a fixed rule of the owner. A player who knows one of these sites must find everything at once in the next. The pages are not copies: colours, drawings, texts and features belong to each game, but the resemblance should be as close as the game allows.

Do not design another layout and do not ask which one to use. Live examples: [hell2k](https://vfansss.github.io/hell2k/), the reference, and [smashset-forever](https://vfansss.github.io/smashset-forever/). [bomb2k5](https://github.com/VFansss/bomb2k5) follows it too. Measured in a browser on 2026-12-26: on a desktop the blocks they share are in the same order in all three, and on a phone all three bring the Memory Card above the game box, which is [the exception](#on-a-phone) and not the model.

General browser rules are in [web.md](web.md).

- [From top to bottom](#from-top-to-bottom)
- [The game box](#the-game-box)
- [On a phone](#on-a-phone)
- [What stays the same and what is free](#what-stays-the-same-and-what-is-free)
- [Which version to use](#which-version-to-use)
- [Visual style](#visual-style)
- [Bringing it into a project](#bringing-it-into-a-project)
- [Shared browser storage](#shared-browser-storage)
- [Worth taking from smashset-forever](#worth-taking-from-smashset-forever)
- [Known gaps](#known-gaps)

## From top to bottom

| | Block | What it holds | Left out when |
| --- | --- | --- | --- |
| 1 | **Header** | Left: logo, project name, and under it the name of the game. Right: links to Memory Card and Download, then the **GitHub** button, always last | Never. The Download link goes with block 8 |
| 2 | **Notice** | One closable line for a browser known to be slow, today Firefox: thanks, the reason, "try a Chromium-based browser or the native build". On other phone browsers the same line says that the native build is faster and uses less battery. Only one shows at a time, and Firefox wins | The browser is not slower, or there is no native build (`firefoxNotice`, `mobileNotice`) |
| 3 | **Phone banner** | Only on phones: "Play in browser" and "Download native", side by side | Desktop. The second button goes with block 8 |
| 4 | **Game box** | The largest thing on the page. The player drops the file here, presses Play here, and the game runs here | Never |
| 5 | **Bar under the box**, attached to it | Left: status, FPS, gamepad. Right: resolution, sound, show or hide touch controls, **Extra options**, and **Fullscreen** last | Single controls the game does not need |
| 6 | **Memory Card** | One line of explanation, then tabs: **Status** (progress read from the save, and whether the browser protects it), **E2EE Sync** (between devices, through [relay-save-now](worker.md#which-server)), **ZIP File** (export and import) | The Sync tab, without a relay. Status and ZIP stay |
| 7 | **Controls** and **About**, side by side | Controls: keys, gamepad, touch. About: what the project is, that the site has no game data, license, source code, donation line, version | Never |
| 8 | **Download Native** | Why it is better than the browser, the systems available and those to come, one large button to GitHub Releases | No native packages yet (`nativeDownloads`) |
| 9 | **For developers** | Closed at first: runtime log and "Copy diagnostics" | Never |
| 10 | **Footer** | Links: GitHub, Releases, Compatibility, Build from Source, **donation link**. Then one sentence: the game belongs to its owners, the project is unofficial and not affiliated | The donation link, when there is none |

Extra options, sync and confirmations open in a window over the page, not in new sections. Each option is a row with its name, one line that explains it, and the control on the right. Options are saved by themselves.

While the game runs in full screen or on a phone, everything except the box disappears.

## The game box

It changes with its state:

| State | Shows |
| --- | --- |
| Loading | Runtime progress |
| Setup | First visit. Numbered steps: choose or drop the file, "remember it", Play, "start in full screen". Below, one line saying the file stays on this device |
| Ready | Returning player: Play first, with "remove the file from this browser" below |
| Running | Only the game |
| Ended | The game closed or stopped: why, that the saves are kept, and "Play again". smashset-forever and bomb2k5 have it, hell2k does not yet |

Setup and Ready use **the same Play button**, moved between panels, so its settings and events stay the same. A disabled Play says why.

A game that needs no file from the player goes straight to Ready.

## On a phone

**Normally the order is that of the list above**: header, notice, phone banner, game box with its bar, then the Memory Card and the rest. Header links become icons and keep their names for screen readers. Steps, Controls and About go in one column.

**Exception, case by case: the Memory Card above the game box.** It makes sense when people open the page on a phone mostly to move saves to another device, not to play. Propose it with the reason; the owner decides. hell2k, bomb2k5 and smashset-forever do it today, so **code copied from them brings the exception along**:

- To have the normal order, leave out the function that moves the blocks: `prioritizeMobileMemoryCard` at the top of hell2k's `portal.js`, `orderSections` in bomb2k5's `app.js`. The order written in `index.html` is already the normal one. Leave out also `.saves { margin: 0 auto 16px; }` in the phone rules of `portal.css`, or the Memory Card touches the bar above it.
- To keep the exception, really move the elements in the page (`notice.before(memoryCard, banner)`), not only with CSS, so that keyboard and screen readers follow what is seen. The condition is `(max-width: 680px), (hover: none) and (pointer: coarse)`, checked again when it changes.

## What stays the same and what is free

| The same everywhere | Free for each game |
| --- | --- |
| Blocks, their order, and what each one is for | Theme: colours, materials, shapes, logo |
| Names: Memory Card, Controls, About, Download Native, Extra options | Texts about the game, keys, compatibility, credits |
| States of the box, and one Play button | Number of steps: smashset-forever has three, because its game is free to download |
| `id` and class names, so that styles and scripts can be shared | Which tabs, options and footer links exist |

- **Leave a block out, never move or rename it**, not even for the theme.
- **Something new goes into the block that already fits**: a way to move or reset saves is a Memory Card tab, a setting is a row of Extra options, a gesture guide is a line of Controls, a technical tool goes under "For developers". smashset-forever added sound transfer and reset this way, bomb2k5 its touch guide.
- **Any other difference needs the owner's agreement.** Write it with the reason in `docs/LEARNINGS.md`.
- In a project that already has another page, list the differences and propose the change. Do not rewrite it on your own.
- The Android launcher follows the same names, colours and order, with the blocks it needs. bomb2k5's has header with GitHub, game box, bar, Memory Card, Controls, About.

To see the real order, paste this in the browser console, at desktop and phone width:

```js
['.site-header', '.portal-notice', '.mobile-play', '.stage', '.stage-bar', '.saves', '.details', '.native-section', '.dev-tools', '.site-footer']
  .map(s => [s, document.querySelector(s)?.getBoundingClientRect()]).filter(([, r]) => r?.height)
  .sort((a, b) => a[1].top - b[1].top).map(([s]) => s).join(' > ')
```

## Which version to use

**hell2k is the reference.** smashset-forever came first; hell2k rebuilt its layout with themes, feature switches and more functions. When they differ, follow hell2k.

Take the code from the current `master` of [hell2k](https://github.com/VFansss/hell2k), not from memory or an old copy, and note the commit in `.references/NOTES.md`. The portal is not copied into this skill, so there is only one version to keep up to date. Read its [`docs/WEB_PORTAL.md`](https://github.com/VFansss/hell2k/blob/master/docs/WEB_PORTAL.md) first: it explains the principles and how the pieces fit, and for the code it wins over this page. It does not list the blocks in order: that list is the one above.

The code is AGPL-3.0-only except files marked MIT. For a project with another license, ask the owner.

**How the second game did it** (bomb2k5, branch `feature/bring-up`): the owner asked for the same structure, states, sections and wording, with only the theme new.
- hell2k is a submodule. `portal.css`, `coi-serviceworker.js`, `webcodecs_video.js` and `memory_card.js` are taken from it when the site is built (`WEB_FROM_HELL2K` in `build.py`), so corrections arrive by moving the pinned commit.
- Shared scripts take **a small configuration object** instead of being copied: name, save folder and file, relay address, parser, and callbacks such as `onSaveReceived`. Without the object the first game behaves as before. See its `patches/0011` and `0015`.
- The page script was written again (`web/app.js`): it is tied to the program's own functions.

## Visual style

The structure is common, the look is not: this is where each game becomes itself.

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
- **After the game closes**: a "Thanks for playing" panel with "Play again", the Ended state above.
- **Before overwriting a save**: a list of what would change.
- **Reset savegame**, with a countdown before the confirm button works.
- **Save transfer by sound** between two devices, with no server.
- **Private build badge**: "do not redistribute" on builds that contain game data.
- **Links to get the game**, only when it is legally free.

## Known gaps

- smashset-forever is older than the common structure: no browser notice, no Download Native block and no Download link in the header. On phones its banner has one button, "Download for Android", and stands above the Memory Card.
- hell2k and smashset-forever have no social preview tags. Add them in new projects: bomb2k5 has `og:title` and `og:description`, not yet `og:image`.
- hell2k checks that the ISO contains an executable, not that it is the supported edition. Check the disc ID and say which edition is expected.
- There is no neutral version. The second game showed what one would need: the configuration object of `memory_card.js`, and a page script separated from the functions of the program. bomb2k5's patches have not been proposed to hell2k yet: that is the owner's decision.
