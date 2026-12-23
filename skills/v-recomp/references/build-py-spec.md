# What `build.py` should be

**This is a guide, not a law.** It exists so that projects feel the same and good ideas are not lost. If a point does not suit a project, leave it out and say why. Section D is the exception: it keeps game data from being published.

Points are numbered so that a project can name the ones it follows or leaves out. How to write the code is in [build-py.md](build-py.md).

## Two sizes

| | Lite | Full |
| --- | --- | --- |
| For | Small projects, such as a site built by npm or Bun | Recomps, native programs, several platforms, releases |
| File | `assets/optional/build-lite/build.py`, copied and edited | Made by `scaffold.py` |
| Has | Menu, categories, chains. It calls the project's own scripts | Also `build-for.json`, legal check, packages, web server, release notes |

Even a small project gains from it: nobody has to remember whether it uses npm or Bun, or what its scripts are called. Move to the full one when the project needs native builds, packages or releases. Both use the same table, so its entries are copied over with the `script()` helper.

**The idea:** every command belongs to one of six categories, the same in every project. What changes between projects is only the list inside each category.

## A. Commands

**A1. Six categories:**

| Category | Contains | Never does |
| --- | --- | --- |
| `build` | Produces a build | Start it |
| `run` | Starts or serves a build | Compile |
| `install` | What only the person can decide: programs and SDKs missing on the computer | Hold steps that a build needs (see A8) |
| `check` | Tests, game-data check, other checks | Change anything under version control |
| `project` | What looks after the repository: `info`, version bump, icons, synchronising values | Build, run or test the game |
| `chain` | Joins commands of the other categories | Have logic of its own |

**A2. Chains are welcome.** Joining commands, such as build and run, is useful and has its own category, so the others stay simple. A chain runs its steps in order, stops at the first failure, and only calls existing commands. Its name says what it does: `build-run-windows`, `check-all`. Compiling the tests before running them is part of `check cpp`, not a chain.

**A3. Same form on the command line:** `build.py <category> <name>`, for example `build.py run web`. The category alone lists its commands and exits with an error code, so that a workflow which forgot the name does not pass.

**A4. A simple `run` starts what is there** and says which build it is and when it was made. If it is missing, the error gives the chain that builds it.

**A5. Common options have the same name everywhere:** `--lan`, `--port`, `--jobs`.

**A6. Nothing exists that the menu does not show.** `build.py` is the only entry point, for people and pipelines, and there are no hidden commands. The ones people do not need, such as `check-version` and `release-notes` for the release workflow, stay in their own category and have the mark `internal=True`. The menu gathers them in a last section, `INTERNAL`, without a number, each saying who uses it. To move a command in or out, change the mark: its name stays the same, so no workflow breaks. A test compares the menu with the table.

**A7. The project declares, the program does the rest.** Each project has one table of its commands: category, name, description, steps. Menu, help and command line all come from it, so they cannot disagree. The table stays in Python: in a JSON file it would save few lines and need code to read and check it. JSON is for **choices**, such as `build-for.json`, not for instructions.

**A8. A command prepares what it needs by itself.** A fresh clone needs one command. If a build needs a patched framework, npm packages, the extracted game or generated code, it makes them, says so, and does nothing when they are ready. An error that says "run this other command first" is a step the program should have done. These steps are functions, not commands. Two exceptions:

- it never installs programs on the computer: `install tools` says which are missing and how to get them;
- what it cannot know, such as where the player's ISO is, it asks once. Without a terminal, as in a workflow, it stops with a clear error.

Each step writes a mark when it finishes. The mark holds what the result depends on, such as the pinned commit and a hash of the patches, so an interrupted or outdated step runs again.

**A9. Two commands with nearly the same result become one.** `build windows` also makes the zip for players: it takes seconds, and shows at once when the program works only on the developer's computer. Keep two only when the files really differ, such as an APK with a debug key and one with the release key.

## B. Platforms and variants

**B1. Command names are smart, expressive and useful.** That is the requirement; the names in this document are good defaults, not carved in stone. Someone who reads a name should know what comes out. The defaults for platforms are `windows`, `linux`, `macos`, `web`, `android-debug`, `android-release`.

In a cross-platform project every system has commands that work and read well. The system used for development may come first and have more of them: extra variants, shortcuts, a richer `testing` list. Asking for a build this system cannot make gives an error that says so.

**B2. Variants belong to the project.** One has a build with generated code, another a single-file page, another none. A variant is one more entry in the table, with its own name (`web`, `web-aot`, `web-single`). The plain name is always the public version. **Android is the exception: `android-debug` and `android-release`, with no plain `android`.** They are Android's own words (Gradle makes `app-debug.apk` and `app-release.apk`), and both are used often: the first is signed with a test key and goes on the developer's phone, the second is signed with the real key and goes to players. In the file name only `debug` is written (B6). The presence of some file on the disk never changes what is built.

**A private build is the public one plus the game**, whenever the public one is fast enough. The owner then tests the same engine that players get, instead of a second one with its own bugs, and compiling takes minutes. hell2k's private builds first contained the game's translated code too, for speed: about an hour to compile, and no longer needed once the JIT existed. Measure before dropping it, and keep the old way as one `internal` command if it may still be useful.

**B3. Different variants never share a folder or a file name.** Each has the folder of its command (B7). The name also says the processor type when it matters.

**B4. Builds that go together are listed in `config/build-for.json`**, and each list becomes a chain with the same name:

| List | Command | Who changes it |
| --- | --- | --- |
| `testing` | `chain for-testing` | Anyone, any time. `config/build-for.local.json`, ignored by git, replaces it on one computer |
| `release` | `chain for-release`, which runs `chain check-all` first | A pull request: the release workflow uses it too |
| `private` | `chain for-private` | A pull request. Never used by a workflow |

An empty or missing list has no command. A single build, such as the site, needs no list. The file only says **which** builds: how each is made, and whether it is private, is in the code. `build.py` refuses a private build in a public list, so a mistake in the file cannot publish game data. Builds this system cannot make are skipped and named at the end; if it can make none of them, the command fails.

**B5. Names match across categories.** What `build web` produces is what `run web` starts.

**B6. The name of a finished file matters.** It is what a player sees in the downloads folder, sends to a friend or quotes in a bug report, far from the page that explained it. It must say by itself what it is:

`<project>-<version>-<system>-<processor>[-<variant>].<extension>`

| File | Example |
| --- | --- |
| For players | `mygame-1.2.0-windows-x64.zip`, `mygame-1.2.0-android-arm64.apk` |
| For players, one file for several processors | `mygame-1.2.0-android-universal.apk`, `mygame-1.2.0-macos-universal.zip` |
| Not for players | `mygame-1.2.0-android-arm64-debug.apk`, `…-unsigned.apk` |
| Private | `DO-NOT-REDISTRIBUTE-mygame-1.2.0-android-arm64.apk` |

- **The version is always there**, read from `VERSION`, never typed by hand. Without it, two downloads of different versions look the same.
- **The plain name is the one for players.** A variant is written only when the file is something else, so `release` is never needed.
- Lower case, hyphens, no spaces. Systems and processors are written as in the commands: `windows`, not `win`; `x64`, `arm64`, or `universal` when one file holds the code for several processors. Android and macOS both use this word.
- Programs and folders **inside** a package keep a fixed name (`mygame.exe`), so shortcuts and saves survive an update.
- One function in `build.py` makes the name for every package. Workflows find the files with a pattern such as `mygame-*-windows-x64.zip`.

**B7. Three folders, and each has one meaning.**

| Folder | Contains | If you delete it |
| --- | --- | --- |
| `build/` | The compiler's workshop: one folder per preset | Everything is compiled again |
| `dist/<command>/` | Finished, can be published | Run the command again |
| `private/<command>/` | Finished, **(! Do not redistribute)** | Run the command again |

The folder has the name of the command: `build web` fills `dist/web/`, `build windows-private` fills `private/windows-private/`. Nobody has to look for a result, and nobody has to know what the CMake presets are called. All three are in `.gitignore`. `private/` is outside `dist/` on purpose: "everything in `dist/` can be shared" must have no exceptions.

**B8. A folder holds only the last build.** Each command empties its own folder, and no other, before writing there. The computer stays clean, `run` has one thing to start, and a pipeline that uploads `dist/windows/*.zip` cannot pick up an old version. Things to know:

- Empty it only after compiling succeeded, so a mistake in the code does not cost you the last working build.
- Older versions are kept by GitHub Releases. For an unpublished one, copy the package elsewhere; to work on two versions often, use `git worktree`, where each copy has its own `dist/`.
- Two builds of the same `VERSION` have the same name, even if the code differs. A release is published once, so this only concerns tests: `run` says when the build was made.
- On Windows a running program cannot be deleted. Say "close the program", not a traceback.
- Never store there what a person would miss: files a program writes beside itself, such as saves, are deleted with the folder.

**B9. The program ready to start, and its package beside it:**

```
dist/windows/
  mygame/                          run windows starts this
    mygame.exe
  mygame-1.2.0-windows-x64.zip     players get this; it contains the folder mygame/
```

The package has one folder at the top, so extracting it does not scatter files. Both come from the same files: what the developer tries is what the player receives.

**B10. One system can have several packages**, side by side in the same folder. The extension already tells them apart. Start with one per system and add another when somebody needs it, because each has to be tested:

| System | First | Later, if useful |
| --- | --- | --- |
| Windows | `.zip` | Installer |
| Linux | `.tar.gz` | AppImage (one file, most distributions), Flatpak (also for Steam Deck), `.deb` |
| macOS | `.zip` with the `.app` inside | `.dmg` |

A format that is slow or needs special tools, such as Flatpak, gets its own command. Limits of Linux and macOS packages are in [linux-macos.md](linux-macos.md).

## C. Honesty

**C1. The last lines say what happened**: what was built, which variant, where the file is or which address to open.

**C2. Skipped work is listed at the end**, with the reason. On CI, a skipped part that was expected is an error.

**C3. `check` and packaging never use an old program.** They compile first, which takes a moment when nothing changed, or say clearly that they did not.

**C4. Errors say what to do next**, without a traceback, and exit with a code other than zero.

**C5. Building does not modify files under version control.** Synchronising versions or links is a separate command.

## D. Safety

**D1. `build` checks the finished file for game data** before placing it in `dist/`: the zip, the APK, the site. Checking the repository is not enough.

**D2. A private build cannot be packaged for publication, and it says so.** Compiling one is the owner's decision: agents do not start it to verify a change, they say it was not tried. It contains game data or code made from it, so sharing it is illegal. The menu puts `(! Do not redistribute)` to the left of its name, as in `(! Do not redistribute) Build - Windows x64 + game`. A single file that is easy to pass around, such as an APK, carries `DO-NOT-REDISTRIBUTE-` at the start of its name. All private builds land in `private/`, and `chain for-private` makes them all.

**D3. Only public files reach `dist/`.** Private ones have their own folder outside it (B7).

## E. Pipelines

**E1. CI and releases use `build.py`** for compiling, testing, checking and packaging. The file a developer builds and the file published come from the same code.

**E2. Commands used by workflows are a contract.** They change together with the workflow, in the same pull request.

**E3. A test reads the workflows** and checks that every `build.py` command written there is still accepted.

**E4. Build once, publish that file.** Build jobs pass their files to the publishing job, which only checks and publishes them. Nothing is compiled again after the tests.

**E5. Several small steps are the preferred shape** *(welcome, not required)*. Slim commands let each job do one thing: build jobs hand their files to a later job that only publishes. The workflow stays shorter and runs nothing it does not need. Not every pipeline suits this; one job calling a chain is fine for a small project.

**E6. The release path is tried without publishing** after every change to it.

## F. Menu

**F1. All commands are shown, divided by category**, with a title for each. Longer variants go further down. Chains are the last numbered section, from the shortest to the longest. Internal commands close the menu, without numbers.

**F2. A number starts the command, with no further questions.** The first digit is the category (1 build, 2 run, 3 install, 4 check, 5 project, 6 chain), so adding a build does not change the numbers of the others. At most nine per category. Numbers are for the menu only: scripts and pipelines use names.

**F3. Each entry shows its command**, so the menu teaches the command line. Builds are called like the jobs of the pipeline: `Build - Windows x64`. `build.py` adds the category. Only in the `INTERNAL` section, which mixes categories, it is in capitals and comes first: `BUILD - (! Do not redistribute) Web + game, for debugging`.

**F4. A chain shows the result first, then its steps**, with the categories in capitals: `Run fresh Windows x64 build`, `BUILD > RUN`. `build.py` writes the steps from the chain itself, so they cannot be wrong.

**F5. The public version is always in the menu.** Obvious, and it has been forgotten.

## G. Code

**G1. Python standard library only**, on Windows, Linux and macOS.

**G2. One file.** `build.py` holds everything, in titled sections, with the commands near the end. Parts common to many projects are improved in the skeleton first, then brought to the others when useful.

**G3. Tools are found by `build.py`**, including the right Java, without changing the machine's settings.

## Bringing an existing project in line

One section at a time, starting from D. Before changing anything, download what the current pipeline produces and inspect it: it may already be broken. Workflows, tests and habits know the old names, so move the workflows in the same pull request. Then either keep each old name as a hidden alias for a while, or make it stop with a message that gives the new one.
