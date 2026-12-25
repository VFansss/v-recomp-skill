# v-recomp-skill

An [Agent Skill](https://agentskills.io) with my method for cross-platform game recomps: repository layout, `build.py`, CI and releases, web, Android, Cloudflare Worker, and keeping game data out of everything public.

It is opinionated: it records what worked in [hell2k](https://github.com/VFansss/hell2k), [bomb2k5](https://github.com/VFansss/bomb2k5), [smashset-forever](https://github.com/VFansss/smashset-forever) and [colline](https://github.com/VFansss/colline). Fork it and change the rules to suit your own projects.

## Install

You need [Node.js](https://nodejs.org) and Git. On any system:

```
npx skills add VFansss/v-recomp-skill --skill '*' -g
```

It asks which of your agents should get it. `-g` makes it available in all your projects, and `--skill '*'` includes the two [commands](#commands). Then open a **new** agent session.

| You want | Change |
| --- | --- |
| No questions | Name the agents and add `-y`: `-a claude-code -a codex -a antigravity -y` |
| Only in one project, shared with whoever clones it | Run it in that project without `-g`, and commit the files it creates |
| To try your own changes | In a local clone, use `.` instead of `VFansss/v-recomp-skill` |

Avoid `--all`: it creates a folder for every agent it knows, even those you do not use. In PowerShell write `npx.cmd` if scripts are blocked.

## Update

New versions do not arrive by themselves. To get the latest from this repository:

```
npx skills update -g
```

| Command | What it does |
| --- | --- |
| `npx skills check -g` | Says whether there is something new, without installing it |
| `npx skills list -g` | Shows what is installed, and for which agents |
| `npx skills remove -g v-recomp v-braindump v-recomp-learn` | Uninstalls it |

An update replaces the installed copy, so do not edit that one: change a clone or a fork. If this repository gains a new skill, run the install command again to get it.

## Use

Open a new agent session in the project folder. Ask in plain words, in any language, and name the skill so it is certain to load. In Claude Code you can also type `/v-recomp`.

### Start a new project

Open the agent in an empty folder:

> Use the v-recomp skill to start a new project: game X, original platform Y. My copy of the game is in `<path>`.

It asks what it cannot work out (recompilation or rewrite, first platform, license), then generates a skeleton that already builds and passes its tests.

### Apply it to an existing repository

Go in three steps, so nothing changes before you have seen it.

1. **Compare.** Nothing is modified:
   > Compare this repository with the v-recomp skill. Do not change anything. List missing safety rules, missing defaults and deliberate differences.
2. **Choose.** Differences are often fine. For the ones you want to keep:
   > Keep our branch strategy, and write the reason in `docs/LEARNINGS.md`.
3. **Apply,** one topic at a time, on a branch:
   > On a new branch, bring in the legal check and `BUILDING.md` from v-recomp. Leave our `build.py` structure as it is.

The project's own `AGENTS.md` and `docs/LEARNINGS.md` always win over the skill, and existing files are not overwritten by its templates.

### Ask for one topic

> Use v-recomp: which repositories and first steps do you suggest for a PSP game?

> Use v-recomp to add a release workflow.

> Check this repository's GitHub protections against v-recomp.

> We finished a milestone. What did we learn that belongs in v-recomp?

### Commands

Two short commands collect what agents learn, so it is not lost when their sessions close. In Claude Code type them as shown; in other agents, call the skill by name.

| Command | Use |
| --- | --- |
| `/v-braindump` | In each session, before closing it. Writes its lessons to `C:\handoff\<project>\` (`~/handoff/<project>/` on Linux and macOS). Works in any project |
| `/v-recomp-learn` | Once, at the end. Reads those files and brings what is useful into this repository |

## Layout

```
skills/v-recomp/
  SKILL.md             entry point: rules, workflow, index
  references/          one topic per file, read only when needed
    knowledge/         experience by kind of game: PSP, old Windows games, clean room
  scripts/scaffold.py  creates a new project
  assets/project/      templates used by the scaffolder
  assets/optional/     release and Pages workflows, GitHub rulesets, AGENTS.md blocks, storage test, 3D format restorer
skills/commands/       one folder per command: v-braindump, v-recomp-learn
tests/                 scaffolds a project, builds, tests and packages it
```

## Maintain

Edit this repository, never the installed copy. Before committing, run (needs CMake, Ninja, a C++20 compiler):

```
py -m unittest discover -s tests
```

The same test can be started by hand on Windows, Linux and macOS from the Actions tab. Nothing runs automatically.

Add only lessons that would help a different game. Experience tied to a console or a method goes in `references/knowledge/`, one file each. Facts about one game belong in that project's `docs/LEARNINGS.md`.

## License

[MIT](LICENSE)
