# Project layout and knowledge files

```
build.py  VERSION  CMakeLists.txt  CMakePresets.json
AGENTS.md  README.md  BUILDING.md  THIRD_PARTY_LICENSES.md  LICENSE
config/        settings shared by several platforms, publish_check.json
src/core/      portable logic            src/app/ or src/platform/   host code
tests/  tools/  docs/LEARNINGS.md
patches/       ordered changes to pinned frameworks       (recomp only)
web/  android/  server/  packaging/  media/               (when needed)
.references/   read-only references and local game copy   (gitignored)
work/          extracted files, generated code, frameworks (gitignored)
build/  dist/  outputs                                    (gitignored)
```

Data used by more than one platform, such as control mappings, lives once in `config/` and is read by all of them.

## `README.md` and `BUILDING.md`

`README.md` is for players: what it is, how to play, legal notice, credits. It always links `BUILDING.md`, which holds requirements, every `build.py` command and per-platform notes. Keep build instructions out of the README so there is one copy to maintain. A scaffolded test fails when a `build.py` command is missing from `BUILDING.md`.

## `.references/`

Holds clones of useful repositories and the local game copy. It is read-only so that a reference still shows what its author wrote, and gitignored so nothing leaks.

`NOTES.md` is the index. For each entry record upstream URL, commit, license, and **what to take from it**, down to file names: "GE renderer: `ge.cpp`, `ge_gl.cpp`" saves the next session an hour; "useful PSP project" does not.

- Consult it before designing something from scratch.
- Adapt, do not blindly copy. This project's rules win.
- Never import from it at build time. Needed code is copied with its license, fetched at a pinned commit, or patched.

As `.references/` is not in git, a fresh clone has none. Facts others need belong in `docs/`.

## `docs/LEARNINGS.md`

The project's memory across sessions and agents. Read it first. Record in the same commit:
- confirmed facts, with address, size or hash and how they were verified;
- traps: symptom, root cause, fix, regression test;
- decisions, with date and reason;
- dead ends, so nobody repeats them.

Mark hypotheses as such. When a section grows into a specification (save format, archive format), move it to its own document and link it.

## `AGENTS.md`

Short rules that must hold on every task. A skill loads only when it seems relevant, so non-negotiable rules must be here and enforced in CI, not only in this skill. Machine-specific details (install paths, JDK locations) do not belong in it: `build.py info` detects them.
