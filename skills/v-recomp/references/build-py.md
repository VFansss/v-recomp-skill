# `build.py`

One command for people, agents and CI. If CI does something `build.py` cannot, a developer cannot reproduce a CI failure.

What it must do, and why, is in [build-py-spec.md](build-py-spec.md). This page is about writing it.

## Contract

- Python 3.11+, standard library only.
- One table, `COMMANDS`, generates the menu, the help and the command line. Tests check the order, the chains, `BUILDING.md` and the commands written in the workflows.
- Expected failures raise `ToolError` with a message that says how to fix them. No tracebacks for a missing tool.
- Tools are found through `PATH`, then environment variables, then usual install folders. Never hardcode one machine's path.
- Subprocesses get argument lists, never shell strings.
- Skipped work is announced. A test run that silently omits the C++ suite because the binary is missing reads as success.

In docs, write `py build.py` for Windows and mention `python3` for macOS and Linux. On Windows `python` may be the Microsoft Store alias.

## Commands

| Category | In template | Add when needed |
| --- | --- | --- |
| `build` | `windows`, `linux`, `macos`, which also make the package, and each with `-debug` | `web`, `android-debug`, `android-release`, the project's variants |
| `run` | `windows`, `linux`, `macos`, `web` (remove it when there is no web target) | `dev` (live reload), `relay` |
| `install` | `tools` | Rarely anything: see below |
| `check` | `legal`, `python`, `cpp` | `server`, `browser` |
| `project` | `info`, `bump-patch`, `bump-minor`; internal: `check-version`, `release-notes` | `icons`, `sync` |
| `chain` | `build-run-windows` and siblings, `check-all`; `for-testing` and `for-release` from `config/build-for.json` | `build-run-web`, `for-private` |

**Steps that builds need are functions**, called at the start of the commands that need them: `need_framework()` checks out the submodule and applies `patches/`, `need_game()` finds or asks for the player's copy and unpacks it into `work/`, `need_game_code()` calls both and writes the generated code. Each returns at once when its mark is current. Before replacing a patched submodule, `git stash` it, so that no hand-made edit is lost. hell2k's `build.py` has all three.

Fail clearly when a patch does not apply. Create patches with `git format-patch`: the file then says who made the change and why, and PowerShell's `>` makes a plain `git diff` UTF-16. Test that every patch starts with `From:` and `Subject:` lines and has no UTF-16 mark, and try the series on a fresh clone before pushing.

### A framework as a submodule with patches

For a framework or for the shared host of another game (bomb2k5 on hell2k):

- Edit inside the submodule, then `build.py project save-patch <name>` writes only the difference from the patches already there. It uses an index of its own, so the submodule's stays as it was: `GIT_INDEX_FILE=<temporary file>`, `git read-tree HEAD`, `git apply --cached` of the earlier patches, `git add --intent-to-add`, `git diff`.
- The mark left by the build holds the pinned commit and a hash of the patches, ignoring line endings.
- **Two builds at once collide**: `Unable to create '.../index.lock': File exists`, because both prepare the submodule. Run them one after the other. Checks that do not touch it can run beside a build.
- **A new worktree has the submodule without the patches.** What you read there is the original. Apply them first by calling the function that builds use: `py -c "import build; build.need_framework()"`.
- `git submodule update --init --reference <main clone>/<path> <path>` takes the objects from the clone you already have.
- On Windows generate patches with the user's own `core.autocrlf`: with `false`, a CRLF checkout shows every line as changed. A script that edits those files must put the line endings back.
- **Numbers across branches.** Two branches can both create patch 0014. Leave a gap for the one not yet published, and do not trust a number made by counting files.

`run web` and `run dev`, when they start more than one process:
- check first that every port is free, and say which one is busy and what uses it. On Windows Python's `http.server` **shares a busy port without an error**, and either server may answer: set `allow_reuse_address = False`, as the template does;
- print the address only when the page is ready, and again after each rebuild;
- mark each line with the program it comes from, and replace characters the console cannot print;
- stop all the processes together.

**Every build ends in the same three steps:** compile in `build/<preset>/`, call `new_output()` to empty the command's folder, copy there only what is finished and check it. `package_name()` makes the name of every package.

Every new command goes into `BUILDING.md` in the same commit.

## CMake

- Presets have the same name on every OS (`native`, `native-debug`, `web`). Host differences are handled in CMake. A preset called `win-x64` that also builds on Linux misleads everyone.
- `build.py` reads preset names from `CMakePresets.json`; add targets there first.
- Options are prefixed with the project name. The one that excludes generated code defaults to the publishable setting, so a mistake produces a slow build rather than an illegal one.
- Pin `FetchContent` dependencies to a tag or commit. With a commit hash, leave out `GIT_SHALLOW TRUE`. `-DFETCHCONTENT_SOURCE_DIR_<NAME>=<folder>` lets several presets share one download.
- Build with `cmake --build --preset <name>`. A folder written by hand in a workflow breaks when the preset's `binaryDir` changes.
- When two targets in one folder need incompatible settings, build them by name with `--target`.
- Include third-party headers as `SYSTEM PRIVATE`, and keep header-only libraries in a single source file: your own code can then stay free of warnings.
- **Icon of the Windows program:** a file `packaging/windows/<name>.rc` with `1 ICON "<name>.ico"` (sizes 16, 24, 32, 48, 64, 128, 256), added with `target_sources`. It is enough: Explorer and the taskbar use it, and SDL3 gives the first icon of the program to its windows by itself (tried with 3.2.8). No `WM_SETICON` is needed.
- **No console window for players:** build the Windows program as `WIN32_EXECUTABLE`, and keep a separate headless target for tests and dumps. Shells do not wait for a windowed program, but output through a pipe still works. Call `AttachConsole` only if there is no valid output handle already.

## Traps

- **Everything fails after the project folder was renamed or moved:** CMake's cache holds the absolute path. Move the old `build/<preset>` aside and configure again.
- `Permission denied` while linking on Windows: the program still runs, often a forgotten test. Keep the PID of each instance and stop that one, never by program name: it could be the owner's.
- `subprocess.Popen` on Windows does not find a program given as a relative path with forward slashes. Pass `os.path.abspath(...)`.
- The "N" editions of Windows have no Media Foundation, and a program linked to it does not start there. Load `mfplat.dll` by hand. Not tried on an N edition.
- An optional library used only by tests, with a license that does not fit the project, needs its CMake variable unset for every build that is distributed.
- Windows needs `taskkill /T` to stop a process tree such as npm and its Vite child.
- Windows npm tools are `.cmd` files: resolve them with `shutil.which`, not by bare name.
- Emscripten on Windows may ship `emcc.exe` or `emcc.bat`. Look for both.
- Android's Gradle may need an older JDK than the machine default. Let `build.py` choose one instead of asking users to change `JAVA_HOME`.
- MinGW executables need static runtimes, or their DLLs shipped alongside. The compiler on GitHub (MSYS2) links them as DLLs while others, such as w64devkit, link them statically: the program works for the developer and does not start for players. The template links with `-static`. When adding libraries, also check the import table while packaging, as `missing_dlls` in hell2k's `build.py` does: every imported DLL must be in the package or in Windows' `System32`. Test it by starting the packaged program with only the Windows folders in `PATH`.
- When the same value appears in several files (version, links), generate the copies from one source and add a check that fails if they differ.
- Before publishing, start the packaged program from an empty folder elsewhere: it finds files it used only by luck.
- Tests in Python or Node must say which binary they run, or an old one passes for the new code.

Keep it in one file. When it grows, first remove what nobody uses.
