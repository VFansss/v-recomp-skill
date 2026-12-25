---
name: v-recomp
description: VFansss's method for cross-platform game recompilations, ports and engine reimplementations (Web, Windows, macOS, Linux, Android). Use it to start a new recomp or port, and whenever such a project needs its build.py, CMake presets, CI/release pipeline, GitHub Pages web build, web page or portal around the game, Android build, Cloudflare Worker, .references folder, AGENTS.md, versioning or game-data hygiene set up, changed, reviewed or brought in line with the other projects, and whenever PSP recompilation, PSP-V-JIT, reverse engineering an old Windows game with REA or Ghidra, a clean-room rewrite, or making original 3D models or audio for a game comes up, even if the user only says "new recomp", "nuovo recomp", "porting" or "fai come in hell2k / smashset".
license: MIT
---

# v-recomp

How to start and maintain a game recomp so each project begins from what the previous ones learned.

The goal: one codebase that runs natively on Web, Windows, macOS, Linux and Android, published openly, with zero bytes of the original game in anything public.

## Three levels of rules

Projects legitimately diverge. What matters is knowing which differences are fine.

**Fixed.** Do not change these without the owner saying so.
- No game files, or code generated from them, in git, releases, Pages or CI artifacts. Players bring their own copy. See [legal.md](references/legal.md).
- `build.py` is the single entry point: Python 3, stdlib only, native on every OS. No WSL2, no required shell scripts.
- `BUILDING.md` always exists and is linked from `README.md`. People build either with `build.py` or by reading it, so the two must agree.
- Original game files and reference repositories stay in gitignored folders; `.references/` is read-only.
- The web page around the game has the same structure in every project: same blocks, same order, same names, from the header to the footer with its donation link. Theme, texts and features are the game's own. See [web-portal.md](references/web-portal.md).
- Agents never bump the MAJOR version.
- Tests run without game data. Repository content is in English; talk to the user in their language.

**Default.** Guidelines, not laws: use them unless the project gives a reason not to or the owner confirms another choice. Record it in `docs/LEARNINGS.md` and stop proposing the default.
- C++20, CMake presets, Ninja, SDL3; Emscripten for web; Gradle + NDK for Android.
- AGPL-3.0-only, with separately licensed MIT files where work is meant for upstream projects.
- Features on `feature/*` branches, pull requests into `master`, `vX.Y.Z` tags on `master`; Conventional Commits. Other strategies are fine only with a reason and the owner's explicit request: see [ci-release.md](references/ci-release.md).
- `build/` for unfinished pieces, `dist/<command>/` for what can be published, `private/<command>/` for builds with the game inside; packages named `<project>-<version>-<system>-<processor>`: rules B6 to B10 of [build-py-spec.md](references/build-py-spec.md).
- One root `VERSION` file, so every app, build and tag carries the same number.
- Shared source in `src/`, platform projects in `android/` and `web/`, online services in `server/`, common settings in `config/`: see [project-layout.md](references/project-layout.md).
- Web build on GitHub Pages, deployed from `master` after CI is green; native packages from `v*` tags.
- Online features on a small relay with a pure core plus Bun and Cloudflare Worker adapters.

**Decided per project.** Ask, in one round, only what the request and files do not answer.
1. Which game, edition and platform; does the user have a local copy, and where?
2. Static recompilation, engine reimplementation, or black-box clean room? The last one forbids ever looking inside the executable, so settle it before any analysis. Suggest it only for simple games; the two-role variant is there for reference, not as a default. See [approach.md](references/approach.md).
3. Which platforms come first? All five remain the goal, but one must work first. Linux and macOS are normally built and tested in CI but not published: see [linux-macos.md](references/linux-macos.md).
4. Any upstream to build on or contribute to? That can constrain the license.
5. Is an online feature actually wanted? If not, no server.

## When you know something better

This skill records what worked for its author up to a certain date. It is not the final word.

- **Fixed rules** hold even if you disagree. Say so to the owner, who decides.
- **Defaults** are a starting point. If you know a better option, propose it with the reason and the cost of switching.
- **Technical knowledge** (`references/knowledge/`, traps, versions, repositories, measurements) can be outdated or simply worse than what you know or can find. Compare it with current sources. Between two claims, prefer the one with evidence: a test, a measurement, the upstream code. Newer alone is not better, and neither is "the skill says so".

Tell the user about any difference that changes the work, and do not switch silently. If the skill turns out to be wrong, propose the correction for its source repository.

## Starting a new project

1. Settle the questions above.
2. Read [legal.md](references/legal.md) and [approach.md](references/approach.md), then the matching file in `references/knowledge/`, if there is one.
3. Generate the skeleton (`python3` instead of `py` on macOS and Linux):
   ```
   py <this skill>/scripts/scaffold.py --name my-game --title "My Game Forever" --dest <folder>
   ```
   It never overwrites files. Use the script rather than retyping the templates: it is tested, and it keeps projects comparable.
4. Run `git init -b master`, add `LICENSE` with the full license text, and put the local game copy under `.references/`.
5. Fill `config/publish_check.json` from the real game files before the first commit.
6. In `AGENTS.md`, write the mission and paste the block for the chosen method from `assets/optional/agents/`: `recompilation.md`, `reverse-engineering.md` or `clean-room.md`. Add `minimal.md` only if the owner wants a deliberately small, KISS project. Fill `.references/NOTES.md`. See [project-layout.md](references/project-layout.md).
7. Run `py build.py chain check-all`. The skeleton builds and passes as generated, so a failure here is a toolchain problem worth fixing now.
8. Prove the riskiest assumption with a small measured experiment before building features. [approach.md](references/approach.md) says which one that usually is.

9. When the GitHub repository exists, get the owner to enable the protections in [github-protection.md](references/github-protection.md), and keep reminding them until it is done. Fill in the repository page as described in [ci-release.md](references/ci-release.md).

Add web, Android, release and server parts when the project reaches them. Empty folders and disabled workflows only rot.

## Working on an existing project

Its own `AGENTS.md` and `docs/LEARNINGS.md` win over this skill. Read them first.

To bring a project in line, compare it with this skill and report the differences as: missing safety rule, missing default, or deliberate divergence. Propose changes and let the user choose. Do not rewrite a working `build.py` to match the template.

## What to read

| Task | Read |
| --- | --- |
| What may be published, licenses, clean-room boundaries | [legal.md](references/legal.md) |
| Recomp or reimplementation, first experiments, runtime traps | [approach.md](references/approach.md) |
| **PSP game**: reference repositories, first steps, overlays, PSP-V-JIT | [knowledge/psp.md](references/knowledge/psp.md) |
| PSP game that does not boot, hangs, or draws, saves or sounds wrong | [knowledge/psp-bring-up.md](references/knowledge/psp-bring-up.md) |
| Finding things in the memory of the running game, driving it by script, runs that repeat exactly, 60 FPS, new menu entries, **touch for a game made for buttons** | [running-game.md](references/running-game.md) |
| **Old Windows game**: REA, Ghidra, writing findings, replacing DirectX | [knowledge/windows-games.md](references/knowledge/windows-games.md) |
| **Clean room**: rewriting a game only by observing it | [knowledge/clean-room.md](references/knowledge/clean-room.md) |
| Recognising the player's edition, hashes, finding and importing their files | [player-files.md](references/player-files.md) |
| Folders, `.references/`, which documents to write and where | [project-layout.md](references/project-layout.md) |
| Adding or changing `build.py` commands and presets | [build-py-spec.md](references/build-py-spec.md) for the rules, [build-py.md](references/build-py.md) for how |
| Branches, changelog, CI, releases, Pages deploy, versioning, GitHub page (topics, social preview) | [ci-release.md](references/ci-release.md) |
| GitHub rulesets, secret blocking, what agents must not bypass | [github-protection.md](references/github-protection.md) |
| Browser build, storage and keeping saves safe, threads | [web.md](references/web.md) |
| **The web page around the game**: the structure every project follows, block by block, on desktop and phone; style; reusing hell2k's code | [web-portal.md](references/web-portal.md) |
| APK, signing, launcher, backup, checklist before the first public APK | [android.md](references/android.md) |
| Linux, Steam Deck and macOS packages (mostly others' experience) | [linux-macos.md](references/linux-macos.md) |
| Which relay server to use, Worker, save sync, online matches, Cloudflare traps | [worker.md](references/worker.md) |
| Making original 3D models (Meshy), **saving space by keeping only the GLB and rebuilding FBX, OBJ, USDZ, STL with Blender**, audio, large amounts of text | [original-assets.md](references/original-assets.md) |
| Checking pictures, sound, browser or phone without a person; a computer without a graphics card; a program that hangs; flaky or non-deterministic tests; measuring speed | [testing.md](references/testing.md) |
| Shell traps on Windows, several agents or worktrees, large merges, collecting lessons from sessions | [working-with-agents.md](references/working-with-agents.md) |

`assets/optional/` holds files to copy when needed: a small `build.py` for simple projects, release and Pages workflows, GitHub rulesets, `AGENTS.md` blocks by method, a test that keeps the browser storage names of each site apart, and the Blender script that rebuilds 3D formats from a GLB.

## Keeping this skill current

At the end of a milestone, ask what was learned that would help a different game. Start from the lessons marked **Reusable** in `docs/LEARNINGS.md`. Only those belong here; facts about one game stay in its `docs/LEARNINGS.md`. When several sessions or worktrees are about to close, suggest `/v-braindump` in each and then `/v-recomp-learn` once: see [the handoff](references/working-with-agents.md#handoff-collecting-lessons-from-sessions).

Where it goes: experience tied to a kind of game (a console, an old PC system, a method) in its file under `references/knowledge/`; anything valid for every project in the topic files. A new console gets a new file there, with the same outline as `psp.md`: reference repositories with commit, license and what to take; first steps; traps; measured results; what is not known yet. Add its row to the table above. When you check or change one of these files, update its "Last reviewed" date.

When the user asks to add something to the skill, or agrees to your proposal:

1. Work in the source repository, <https://github.com/VFansss/v-recomp-skill>, never in the installed copy, which the next update overwrites. Use the user's local clone if there is one (ask where), otherwise clone it into a temporary folder.
2. Pull first. Search for the topic and correct or extend what is there instead of adding a second version of it.
3. Write it so that it helps a different game: symptom, cause, fix. Say how it was verified, or that it was not. The repository is public: no personal paths, secrets, private project names or game data.
4. Run the tests described in its `README.md`, show the user the change, and commit. Push only with the user's permission; people without write access open a pull request or keep a fork.
5. Remind the user to run `npx skills update -g`, so that other projects receive it.
