# v-recomp-skill

[![CI](https://github.com/VFansss/v-recomp-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/VFansss/v-recomp-skill/actions/workflows/ci.yml)

An [Agent Skill](https://agentskills.io) with my method for cross-platform game recomps: repository layout, `build.py`, CI and releases, web, Android, Cloudflare Worker, and keeping game data out of everything public.

It is opinionated: it records what worked in [hell2k](https://github.com/VFansss/hell2k) and [smashset-forever](https://github.com/VFansss/smashset-forever). Fork it and change the rules to suit your own projects.

## Install

```
npx skills add VFansss/v-recomp-skill -g -a claude-code -a codex -a antigravity
```

From a local clone, replace the repository name with `.`. Update with `npx skills update -g`. In PowerShell use `npx.cmd` if scripts are blocked.

## Use

> Use the v-recomp skill to start a new project: game X, platform Y.

> Compare this repository with v-recomp and tell me what is missing.

## Layout

```
skills/v-recomp/
  SKILL.md             entry point: rules, workflow, index
  references/          one topic per file, read only when needed
  scripts/scaffold.py  creates a new project
  assets/project/      templates used by the scaffolder
  assets/optional/     release and Pages workflows, GitHub rulesets
tests/                 scaffolds a project, builds, tests and packages it
```

## Maintain

Edit this repository, never the installed copy. Before committing, run (needs CMake, Ninja, a C++20 compiler):

```
py -m unittest discover -s tests
```

Add only lessons that would help a different game. Facts about one game belong in that project's `docs/LEARNINGS.md`.

## License

[MIT](LICENSE)
