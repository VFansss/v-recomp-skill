# Choosing the approach and starting well

## Recompilation or reimplementation

| | Static recompilation | Engine reimplementation |
| --- | --- | --- |
| Fits | Console games with a known CPU and an existing recomp framework | Small PC games whose logic can be fully documented |
| Main work | OS and hardware emulation (HLE), graphics, audio | Reverse engineering and rewriting the logic |
| Public build | Interpreter or JIT, because AOT output is game code | The engine itself, fully original |
| Example | [hell2k](https://github.com/VFansss/hell2k) (PSP) | [smashset-forever](https://github.com/VFansss/smashset-forever) (Windows) |

## First experiment

Before designing features, test the assumption that would sink the project and write the numbers in `docs/LEARNINGS.md`.

For a recomp it is usually: **is the public build, with no generated code, fast enough in a browser?** Boot the real executable headless with the interpreter, then measure frame time native and in WebAssembly. In hell2k this showed the zero-game-code web build was viable before any UI existed.

Also do early:
- list every OS import the executable uses and compare it with what the framework already implements;
- check whether the executable is encrypted, relocatable, or uses code overlays;
- identify asset containers and whether code hides inside them.

For a reimplementation, it is usually determinism: a fixed-timestep core that reproduces a known sequence headless.

## Architecture that has worked

- A platform-free core, testable without a window, and a thin SDL3 host. No OS headers in the core.
- Several execution modes behind one runtime: interpreter as reference and fallback, JIT for public speed, AOT for local speed. Code the AOT or JIT cannot handle falls back to the interpreter instead of halting.
- Verify JIT output against the interpreter bit for bit in automated tests.
- Pin framework commits. Keep changes to them as ordered files in `patches/`, applied by `build.py setup`.
- Game-specific hooks live in a profile folder and verify the game version (known bytes at known addresses) before patching anything.

## Traps already paid for

| Symptom | Cause and lesson |
| --- | --- |
| Files not found only on Windows | CRLF in generated manifests. Write LF explicitly |
| Works on Windows, fails on Linux | File name case. Resolve original game paths case-insensitively |
| Audio slow with a 60 Hz buzz while video is fine | Stream start computed from wall-clock time instead of from the stream's previous end |
| Black or stale textures after a scene change | A guest cache-flush command was ignored |
| White backgrounds | Texture at the end of VRAM rejected as out of bounds instead of clamped |
| AOT halts on rare opcodes | "Not implemented" must route to the interpreter |
| Fresh worktree is suddenly slow | Gitignored generated code is absent, so it silently built interpreter-only. Print the active mode |
| Imported save is overwritten | The game keeps the save in RAM and autosaves it. Restart the guest after importing |
| `<version>` header errors on Windows | A file named `VERSION` on an include path. Never add the repository root as an include directory |

PC games from non-English systems: passing raw high-bit bytes to `isspace` or `tolower` is undefined behaviour. Cast to `unsigned char` first.
