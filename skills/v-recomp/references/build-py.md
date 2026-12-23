# `build.py`

One command for people, agents and CI. If CI does something `build.py` cannot, a developer cannot reproduce a CI failure.

## Contract

- Python 3.11+, standard library only.
- No arguments opens a numbered menu; every entry is also a subcommand, and a test checks that each one parses.
- Expected failures raise `ToolError` with a message that says how to fix them. No tracebacks for a missing tool.
- Tools are found through `PATH`, then environment variables, then usual install folders. Never hardcode one machine's path.
- Subprocesses get argument lists, never shell strings.
- Skipped work is announced. A test run that silently omits the C++ suite because the binary is missing reads as success.

In docs, write `py build.py` for Windows and mention `python3` for macOS and Linux. On Windows `python` may be the Microsoft Store alias.

## Commands

| Command | In template | Purpose |
| --- | :-: | --- |
| `info` | yes | Detected tools, versions, presets |
| `build [preset]` | yes | Configure and build |
| `test` | yes | publish-check, Python tests, native build, C++ tests |
| `publish-check [paths]` | yes | Look for game data in the repo or in built artifacts |
| `package` | yes | Install, check, zip into `dist/` |
| `serve [--lan]` | yes | Static server with COOP/COEP and HTTP Range |
| `check-version`, `release-notes` | yes | Used by the release workflow |
| `setup` | add | Fetch pinned frameworks, apply `patches/`, build host tools |
| `extract` | add | Unpack the player's copy into `work/` |
| `recomp` | add | Generate code into `work/generated/` |
| `run`, `dev` | add | Launch the app; live-reload web server |

`setup` must be safe to run twice: detect patches already applied, and fail clearly when a patch does not apply.

Every new command goes into `BUILDING.md` in the same commit.

## CMake

- Presets have the same name on every OS (`native`, `native-debug`, `web`). Host differences are handled in CMake. A preset called `win-x64` that also builds on Linux misleads everyone.
- `build.py` reads preset names from `CMakePresets.json`; add targets there first.
- Options are prefixed with the project name. The one that excludes generated code defaults to the publishable setting, so a mistake produces a slow build rather than an illegal one.
- Pin `FetchContent` dependencies to a tag or commit.

## Traps

- Windows needs `taskkill /T` to stop a process tree such as npm and its Vite child.
- Windows npm tools are `.cmd` files: resolve them with `shutil.which`, not by bare name.
- Emscripten on Windows may ship `emcc.exe` or `emcc.bat`. Look for both.
- Android's Gradle may need an older JDK than the machine default. Let `build.py` choose one instead of asking users to change `JAVA_HOME`.
- MinGW executables need static runtimes, or their DLLs shipped alongside.

When `build.py` outgrows about a thousand lines, move groups of commands into modules under `tools/` and keep it as the entry point.
