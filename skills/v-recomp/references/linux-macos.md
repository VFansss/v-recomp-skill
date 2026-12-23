# Linux and macOS

*Last reviewed: 2026-12-23.*

> **Little experience of our own.** These platforms have not been a priority. The second half summarises how another project ships them: a good starting point, not a procedure we have tested.

## Current position

- Keep the code portable and let CI build and test both. This is cheap and finds real bugs, such as file name case.
- Do not publish packages by default. Publish one only when the owner asks and someone has played it on a real machine; call it beta until then.
- smashset-forever has published a macOS beta: start from its `build.py` and release workflow.

## How Yakumo ships them

[Yakumo](https://github.com/TeamGDB/Yakumo) is a PSP recomp published for players on both. From its [`docs/LINUX.md`](https://github.com/TeamGDB/Yakumo/blob/main/docs/LINUX.md) and [`docs/MACOS.md`](https://github.com/TeamGDB/Yakumo/blob/main/docs/MACOS.md), also a good model for a guide written for players:

| | Linux | macOS |
| --- | --- | --- |
| Package | Flatpak (recommended, also for Steam Deck) and `.tar.gz` | `.dmg` with the app, Apple Silicon only |
| Data and saves | Flatpak: `~/.var/app/<id>/data/`; otherwise `~/.local/share/` | `~/Library/Application Support/` |
| Player's obstacle | On Steam Deck it must be added to Steam once, as a non-Steam game | macOS blocks the app, which is not notarized |

**Steam Deck**
- The first setup must work with the controller alone. In Game Mode the system's file dialog is missing, so the game needs its own simple file browser, with Home, Downloads and SD cards.
- Flatpak limits access: Yakumo reads the home folder and removable drives, and writes only in its own folder and in Downloads. Exporting saves elsewhere fails.
- Access to controllers through `--device=input` needs Flatpak 1.15.6 or later.

**macOS without a paid Apple account**
- The app is signed ad hoc. At first start the player opens **System Settings → Privacy & Security → Open Anyway**, or runs `xattr -dr com.apple.quarantine /Applications/<App>.app`. **It must be repeated after every update**: write it in the guide.

**Both**
- Publish `SHA256SUMS`, with the command to check it.
- Saves are outside the package, so updating or removing it leaves them alone. Say so.
- For the `.tar.gz`, state the oldest supported glibc. It is that of the machine that builds it, so build on an old distribution to support more players. An AppImage has the same limit.
- Recompiled code can need a larger stack than usual: Yakumo's launcher raises it to 64 MB.

## To be decided

- Which formats after the first (`.tar.gz`, and the `.app` in a `.zip`): see B10 in [build-py-spec.md](build-py-spec.md). The template zips a plain program on macOS; a game for players needs a `.app`.
- Notarization, which needs a paid Apple account, and Intel support.
- Who tests, and on which machine.
