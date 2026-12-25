# Legal and hygiene

This is project policy, not legal advice. Flag unusual cases to the owner.

## What never becomes public

Git, releases, Pages, CI artifacts and issue attachments are all public. None may contain:
- disc images, ROMs, executables, modules or archives from the game;
- extracted assets: textures, audio, video, text dumps;
- decryption keys;
- code generated from the game, **including binaries linked with it**. A statically recompiled `.wasm` or `.exe` contains the game's translated code even when it ships no assets.

So there are two kinds of build:

| Build | Contains | Where it goes |
| --- | --- | --- |
| Public | Runtime, interpreter or JIT, UI. Reads the player's copy at run time | Pages, releases |
| Private | The public program plus the owner's copy of the game. Rarely also code generated from it (AOT), when the interpreter or JIT is too slow | Only the machine that built it |

Private builds that bundle game data are a local convenience: a separate folder (`private/`, in `.gitignore` and outside `dist/`), `(! Do not redistribute)` to the left of the name, refused by packaging.

A few in-game screenshots at native resolution are acceptable for the README. Logos, icons and banners are original artwork.

## Enforcement

`tools/publish_check.py` reads `config/publish_check.json` and works in two modes:
- `build.py check legal` scans tracked and non-ignored files. `build.py chain check-all` runs it first. Do not give it `.`: that also reads the ignored folders, with the game inside, and reported 409 problems in a clean project. The template now refuses it.
- **Generated code inside a compiled program** cannot be recognised by names or headers. Put a text such as `MYGAME-NO-GAME-CODE` in the stub source that is linked only when no generated code is, and refuse a finished program without it, as hell2k's `tools/publish_check.py` does. It fails safe: forgetting the text blocks a legal build and cannot let a private one through.
- `build.py check legal dist/windows` scans built folders and archives, including the contents of APKs and zips.

The second mode matters because outputs are gitignored: a repository scan passes even when the bundle about to be uploaded contains game data. Run it in CI on exactly what gets uploaded.

`config/publish_check.json` is a starting point, not a fixed rule. It is meant to be updated case by case: as shipped it knows only common formats, and passes with a warning until it has rules for this game. Review it when a new file type is identified and before the first release.

For each game add exact file names, name patterns, and magic bytes of its containers. Magics catch renamed files. If the recompiler does not emit `sub_XXXXXXXX` functions, add its marker.

The check covers the current files, not git history. If game data was ever committed, stop and tell the owner: deleting the file in a new commit does not remove it. Cleaning the history needs `git filter-repo` and a force-push, and the refs of old pull requests keep the files until GitHub support removes them (not tried).

## Licenses

- Default is AGPL-3.0-only. It can include MIT, LGPL-2.1-or-later and GPL-3.0-compatible code. **GPL-2.0-only code is not compatible.** Check each source's actual license; "GPL" alone is not enough.
- Keep every original header. Record project, author, license and affected files in `THIRD_PARTY_LICENSES.md` in the commit that adds the code, and ship the notices in every package.
- MIT, BSD and similar licenses ask for the **copyright line and the license text**, not only a name and a link. Put the full texts in `THIRD_PARTY_LICENSES.md`: packages already include that file.
- With more than one license, the README has a closed table of what is under which: "everything not listed below" first, then the exceptions. Never "including…". Headers in every file are not needed.
- No license file means no permission to reuse the code.
- For downloaded music, sounds and fonts, read the license **inside the archive**, not only the web page: it may require an exact credit line. Copy that line as written, and record every change made to the file, such as conversion or volume.

## Clean-room MIT boundary

Some upstreams accept only MIT work with no GPL influence. To contribute there:
- put original parsers, format notes and tools in dedicated files with their own MIT header;
- write them from observation of the data, without consulting GPL sources for that format;
- never move code from the AGPL part into them unless the owner wrote all of it.

A project that must never read the original executable follows [knowledge/clean-room.md](knowledge/clean-room.md).

For engine reimplementations that do read it, document behaviour first (formats, formulas, state transitions, addresses), then write original code from the documentation. Do not paste decompiler output or translate it line by line. Describe this honestly: it is independent reimplementation, not a formal two-team clean room.
