# Choosing the approach and starting well

## Recompilation or reimplementation

| | Static recompilation | Engine reimplementation | Clean room |
| --- | --- | --- | --- |
| Fits | Console games with a known CPU and an existing recomp framework | Small PC games whose logic can be fully documented | Simple games only, understandable from the outside |
| Main work | OS and hardware emulation (HLE), graphics, audio | Reverse engineering and rewriting the logic | Measuring and rewriting, never reading the executable |
| Public build | Interpreter or JIT, because AOT output is game code | The engine itself, fully original | Everything, with original artwork |
| Example | [hell2k](https://github.com/VFansss/hell2k), [bomb2k5](https://github.com/VFansss/bomb2k5) (PSP) | [smashset-forever](https://github.com/VFansss/smashset-forever) (Windows) | [colline](https://github.com/VFansss/colline) (browser) |
| Read next | [knowledge/psp.md](knowledge/psp.md) for PSP | [knowledge/windows-games.md](knowledge/windows-games.md) | [knowledge/clean-room.md](knowledge/clean-room.md) |

## First experiment

Before designing features, test the assumption that would sink the project and write the numbers in `docs/LEARNINGS.md`.

For a recomp it is usually: **is the public build, with no generated code, fast enough in a browser?** Boot the real executable headless with the interpreter, then measure frame time native and in WebAssembly. In hell2k this showed the zero-game-code web build was viable before any UI existed.

Also do early:
- list every OS import the executable uses and compare it with what the framework already implements;
- identify the exact edition: see [player-files.md](player-files.md);
- check whether the executable is encrypted, relocatable, or uses code overlays;
- identify asset containers and whether code hides inside them.

For a reimplementation, it is usually determinism: a fixed-timestep core that reproduces a known sequence headless.

## Architecture that has worked

- A platform-free core, testable without a window, and a thin SDL3 host. No OS headers in the core.
- Several execution modes behind one runtime: interpreter as reference and fallback, JIT for speed, and AOT only if measurements show that both are too slow: it cannot be published, takes long to compile and is a second engine to test. Code the AOT or JIT cannot handle falls back to the interpreter instead of halting.
- Verify JIT output against the interpreter bit for bit in automated tests.
- Pin frameworks as Git submodules in `src/third_party/`. Keep changes to them as ordered files in `patches/`, applied inside the submodule by the builds that need it, without committing, with `ignore = dirty` in `.gitmodules`. When the pinned commit or a patch changed, the next build prepares the submodule again by itself. A fresh clone must build the public version without `work/`.
- For a second game on the same platform, share the host code and keep only a small adapter per game. Copying it was tried by others and regretted; the first project as a submodule worked: see [psp.md](knowledge/psp.md#a-second-game).
- To script the running game, change its menus or speed, or make it playable by touch, act on its memory and its own functions: see [running-game.md](running-game.md).
- The core reports error **codes**; the interface turns them into text. Translations and tests then do not depend on each other.
- Game-specific hooks live in a profile folder and verify the game version (known bytes at known addresses) before patching anything.

## Traps already paid for

These apply to any project. Those tied to one platform are in its knowledge file.

| Symptom | Cause and lesson |
| --- | --- |
| Files not found only on Windows | CRLF in generated manifests. Write LF explicitly |
| Works on Windows, fails on Linux | File name case. Resolve original game paths case-insensitively |
| Fresh worktree is suddenly slow | Gitignored generated code is absent, so it silently built interpreter-only. Print the active mode |
| One game shows or overwrites another game's saves in the browser | All GitHub Pages sites of one owner share storage. Put the project name in every storage name: see [web-portal.md](web-portal.md#shared-browser-storage) |
| A new project talks to another project's server | Address copied with the code. Search copied files for the old project's name and URLs |
| Imported save is overwritten | The game keeps the save in RAM and autosaves it. Restart the guest after importing; it can be done inside the same window, without closing the application |
| A replay or simulation differs on one OS | `std::sin` and `std::cos` are not identical everywhere: see [testing.md](testing.md#deterministic-simulations) |
| Renaming only the case of a file does nothing on Windows | `exists("Save.dat")` is true for `save.dat`. Read the real names with `directory_iterator` |
| Paths with accents fail on Windows | `SDL_GetBasePath()` returns UTF-8. Build the path from `char8_t` |
| `<version>` header errors on Windows | A file named `VERSION` on an include path. Never add the repository root as an include directory |
