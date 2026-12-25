# Project layout and documents

**This is a guideline, nothing here is set in stone.** Every repository has its own story. The layout works well for a monorepo whose builds are cross-platform by design. If the owner confirms a different choice, that choice is right for that project: follow it, note it in `docs/LEARNINGS.md`, and do not keep proposing the default. Agents suggest changes to an existing layout; they do not reorganise it on their own.

## Folders

| Path | Contents |
| --- | --- |
| `src/` | The shared source: core logic (`src/core/`) and native host code (`src/app/` or `src/platform/`) |
| `android/`, `web/` | One folder per platform that needs its own project or front end around the shared source |
| `server/` | Associated online services, whatever they run on: Cloudflare Worker, Bun, anything else. Not needed with the [shared relay](worker.md#which-server) |
| `config/` | Switches and settings shared by several apps: timings, control mappings, feature flags, project identity, `publish_check.json` |
| `media/` | Original material about the project that anything can reuse: logo, banner, social preview, `media/screenshots/` for the README |
| `packaging/` | What one platform's package needs: icons, manifests, installer files, in `packaging/<platform>/` |
| `docs/` | Documentation |
| `tests/`, `tools/` | Tests; development scripts |
| `patches/` | Ordered changes to pinned frameworks (recomp only) |
| `.references/` | Useful material that must not be committed. Gitignored |
| `work/` | Files extracted or generated from the game. Gitignored, and safe to delete |
| `build/` | Unfinished pieces of the compiler. Gitignored |
| `dist/<command>/` | Finished builds that can be published; only the last one of each command. Gitignored |
| `private/<command>/` | Finished builds with game data or code made from it. **Never publish.** Gitignored |

Create a folder when there is something to put in it.

Boundaries that are easy to blur:
- **`config/` holds choices, not secrets.** Keys and tokens go in ignored `.env` files or GitHub Secrets. A setting used by one app only stays with that app, for example `server/config.json`.
- **`media/` holds masters, `packaging/` holds what is derived from them.** The logo SVG is in `media/`; the `.ico` made from it is in `packaging/windows/`. Say in `media/README.md` how to regenerate them. smashset-forever's `tools/icons.py` makes PNG, ICO and ICNS from a simple SVG with the standard library alone, and bomb2k5's also the Android drawables; the page gets a copy of the same SVG when it is built. Commit the results, so builds need no graphics tool, and add a test that makes them again in a temporary folder and compares.
- **Some tools dictate a location.** Android icons and its manifest must be under `android/app/src/main/`. Do not fight the tool.
- **`build/` is disposable.** Deleting it must never lose anything. Finished results are in `dist/` and `private/`, one folder per command: rules B7 to B10 of [build-py-spec.md](build-py-spec.md).

## `VERSION`

Best practice for every project: one file in the root, one version for everything: native apps, Android, web, server, release tags. Each build reads it; nobody types a version anywhere else. This lets a bug report or two devices that must talk to each other be compared at a glance. Bump rules are in [ci-release.md](ci-release.md).

Then decide case by case. A library published on its own may need its own version, and wire protocols and save formats usually carry a separate number because they change for different reasons.

## `.references/`

The place for anything useful to have nearby but wrong to commit:
- clones of other repositories;
- copyrighted material, such as the ISO and original game files;
- assorted notes, manuals and samples.

It is strictly read-only: a reference must still show what its author wrote. Never import from it in a build. Needed code is copied with its license, fetched at a pinned commit, or patched. Adapt patterns, do not blindly copy.

`NOTES.md` inside it is the index. Record upstream URL, commit, license, and **what to take from each entry**, down to file names: "GE renderer: `ge.cpp`, `ge_gl.cpp`" saves the next session an hour; "useful PSP project" does not. Consult it before designing something from scratch.

When a sibling project already has the clones, copy them (`cp -r`, then `diff -rq` to check) and write an index for this project.

It is not in git, so it is not backed up and a fresh clone or worktree does not have it. That is accepted; just be aware of it, and put facts others need in `docs/`.

## Documents

Root, `docs/` or a bit of both is an arbitrary choice, and any of them is fine. With only a few documents, prefer `docs/`: it keeps the root readable. `README.md`, `BUILDING.md`, `AGENTS.md` and the licenses stay in the root, where people and tools look for them. In an existing project, follow what is already there.

| Document | When | Contents |
| --- | --- | --- |
| `README.md` | Always | For players: what it is, how to play, legal notice, credits. Links `BUILDING.md` |
| `BUILDING.md` | Always | Requirements, every `build.py` command, notes per platform. A scaffolded test fails if a command is missing |
| `AGENTS.md` | Always | Short rules that hold on every task |
| `THIRD_PARTY_LICENSES.md` | Always | Every upstream used |
| `docs/LEARNINGS.md` | Always | Hard-won lessons |
| `docs/BACKLOG.md` | Always | Next steps and known problems |
| `docs/SAVEDATA.md` | Once the save format is understood | Layout, fields, checksums, how it was verified, tested game version |
| `docs/COMPATIBILITY.md` | When the game splits into parts worth tracking: modules, minigames, levels | One row per part: status, platform and device tested, notes |
| `docs/FEATURES.md` | When the owner asks for features over several sessions | One title per feature: what it must do, how it is made, status |
| `DIARY.md` | If the owner wants to follow long work | Progress and stumbles in plain words, about every 15 minutes |

**Reread whole documents at milestones** instead of only adding to them. In one project the main request was missing from the list of features, reusable lessons were buried among memory addresses, and some lines were out of date.

### `README.md`

- **Markdown only, no HTML tags.** `<p align>`, `<img width>` and links around images do not show in many local previewers. `![text](media/banner.svg)` works everywhere, and GitHub makes it clickable. Check that nothing is found: `Select-String -Path README.md -Pattern '<[a-zA-Z/]'`.
- **Nothing that expires**, above all in banners, badges and the social preview, which nobody updates: "multiple themes", not "9 themes".
- **For a release** remove "work in progress" and "no release yet", link the site and the downloads, and mark the platforms still to come as such.

### `LEARNINGS.md`

Significant challenges that were not trivial to overcome and would help here or in other projects. Some of these may never have been written down by anyone, so write them for a stranger: symptom, what misled us, root cause, fix, how it was verified, the test that covers it. Note dead ends too.

Also record decisions with their reason. Leave routine work to git. A long, mixed file is not a problem in itself: a lesson written untidily beats one that is lost. Make it easy to scan with two marks in the titles:
- **Important**: read this before touching the area; ignoring it costs hours or breaks something.
- **Reusable**: applies beyond this game, so it is a candidate for this skill.

Short confirmed facts (addresses, hashes) can stay at the bottom until they deserve their own document. Write it in the commit that solved the problem, while the details are fresh. Mark guesses as hypotheses.

### `BACKLOG.md`

Next steps in broad strokes, and problems found but not fixed yet. When you notice an unrelated bug while working, add a line here instead of widening the current change or forgetting it.

One line per item, with enough context to understand it in three months. Delete finished items: history is in git. Old items are not a problem in themselves. When many look stale, propose a clean-up to the owner with the list of what you would remove; do not prune open items on your own.

### `COMPATIBILITY.md`

Only real tests count: write "Untested" rather than assuming, and record the version tested. Use words that do not promise too much: *Played*, *Opens* (finished only with a cheat), *Partly*, *Untested*, *Missing*. Say also what nobody checked, such as the sound.

### Renaming the project

Do it before the first release. It also changes the save folder, the browser's storage names, the export format and the Android application ID, which can never change afterwards. Tell the owner which saves will no longer be found. `gh repo rename` keeps redirects; update `origin`. The local folder can keep its name: an agent's memory is tied to its path.

### `AGENTS.md`

One common base from the scaffold, plus one block for the method from `assets/optional/agents/`. Project-specific rules, such as architecture boundaries, go in their own section. In an existing project, add only the missing rules and keep its wording.

`minimal.md` is an extra block for projects that are small on purpose. There, also skip the default documents and folders that are not needed yet; the fixed rules still apply. Without that explicit choice, leave agents more freedom and do not impose it.

A skill loads only when it seems relevant, so non-negotiable rules must be here and enforced in CI. Machine-specific paths do not belong in it: `build.py project info` detects them.
