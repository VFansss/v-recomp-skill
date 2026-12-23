# Project layout and documents

These are suggestions: every repository has its own story. They work well for a monorepo whose builds are cross-platform by design. Diverge when there is a reason, and write the reason in `docs/LEARNINGS.md`.

## Folders

| Path | Contents |
| --- | --- |
| `src/` | The shared source: core logic (`src/core/`) and native host code (`src/app/` or `src/platform/`) |
| `android/`, `web/` | One folder per platform that needs its own project or front end around the shared source |
| `server/` | Associated online services. Call it `worker/` if it is only a Cloudflare Worker |
| `config/` | Switches and settings shared by several apps: timings, control mappings, feature flags, project identity, `publish_check.json` |
| `media/` | Original material about the project that anything can reuse: logo, banner, social preview, `media/screenshots/` for the README |
| `packaging/` | What one platform's package needs: icons, manifests, installer files, in `packaging/<platform>/` |
| `docs/` | Documentation |
| `tests/`, `tools/` | Tests; development scripts |
| `patches/` | Ordered changes to pinned frameworks (recomp only) |
| `.references/` | Useful material that must not be committed. Gitignored |
| `work/` | Files extracted or generated from the game, fetched frameworks. Gitignored |
| `build/`, `dist/` | Build output; finished packages. Gitignored |

Create a folder when there is something to put in it.

Boundaries that are easy to blur:
- **`config/` holds choices, not secrets.** Keys and tokens go in ignored `.env` files or GitHub Secrets. A setting used by one app only stays with that app, for example `server/config.json`.
- **`media/` holds masters, `packaging/` holds what is derived from them.** The logo SVG is in `media/`; the `.ico` made from it is in `packaging/windows/`. Say in `media/README.md` how to regenerate them.
- **Some tools dictate a location.** Android icons and its manifest must be under `android/app/src/main/`. Do not fight the tool.
- **`build/` is disposable.** Deleting it must never lose anything.

## `VERSION`

One file in the root, one version for everything: native apps, Android, web, server, release tags. Each build reads it; nobody types a version anywhere else. This lets a bug report or two devices that must talk to each other be compared at a glance. Bump rules are in [ci-release.md](ci-release.md).

A component published separately with its own life, such as a library, may have its own version. Wire protocols and save formats need their own number too, since they change for different reasons.

## `.references/`

The place for anything useful to have nearby but wrong to commit:
- clones of other repositories;
- copyrighted material, such as the ISO and original game files;
- assorted notes, manuals and samples.

It is strictly read-only: a reference must still show what its author wrote. Never import from it in a build. Needed code is copied with its license, fetched at a pinned commit, or patched. Adapt patterns, do not blindly copy.

`NOTES.md` inside it is the index. Record upstream URL, commit, license, and **what to take from each entry**, down to file names: "GE renderer: `ge.cpp`, `ge_gl.cpp`" saves the next session an hour; "useful PSP project" does not. Consult it before designing something from scratch.

Because it is not in git, **it has no backup** and a fresh clone or worktree does not have it. Keep the ISO safe elsewhere, and put facts others need in `docs/`.

## Documents

Documents live in `docs/` or in the root, unless the project is organised differently for a reason. Root: what people and tools look for there (`README.md`, `BUILDING.md`, `AGENTS.md`, licenses). Everything else goes in `docs/` by default. One topic, one file, one place; link instead of repeating.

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

### `LEARNINGS.md`

Significant challenges that were not trivial to overcome and would help here or in other projects. Some of these may never have been written down by anyone, so write them for a stranger: symptom, what misled us, root cause, fix, how it was verified, the test that covers it. Note dead ends too.

Also record decisions with their reason. Do not log routine work; git does that. Short confirmed facts (addresses, hashes) may stay at the bottom until they deserve their own document.

Mark each lesson that applies beyond this game as **Reusable**: those are candidates for this skill. Write it in the commit that solved the problem, while the details are fresh. Mark guesses as hypotheses.

### `BACKLOG.md`

Next steps in broad strokes, and problems found but not fixed yet. When you notice an unrelated bug while working, add a line here instead of widening the current change or forgetting it.

One line per item, with enough context to understand it in three months. Delete finished items: history is in git. If the project uses GitHub Issues, pick one of the two as the main list.

### `COMPATIBILITY.md`

Only real tests count: write "Untested" rather than assuming, and record the version tested.

### `AGENTS.md`

A skill loads only when it seems relevant, so non-negotiable rules must be here and enforced in CI. Machine-specific paths do not belong in it: `build.py info` detects them.
