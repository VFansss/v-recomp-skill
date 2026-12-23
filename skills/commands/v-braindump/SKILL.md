---
name: v-braindump
description: Writes what this session learned about method (environment constraints, toolchain bugs, patterns, dead ends, coordination) to a handoff file outside the repository, so another agent can reuse it. Use only when the user runs /v-braindump or explicitly asks for a braindump or a handoff of lessons learned, in any project.
license: MIT
---

# Braindump

Save the lessons of **this** session before it is closed. Run it in the session that did the work: a new one has nothing to tell. `v-recomp-learn` later collects the files.

Anything the user adds to the command, such as a topic or a folder, narrows or changes what follows.

## Where

Do not modify the repository: no edits, no commits.

Write one file: `<base>/<project>/handoff_<branch or role>.md`

- `<base>` is `C:\temp\handoffs` on Windows, `/tmp/handoffs` elsewhere. `/tmp` may be emptied at restart: say so.
- `<project>` is the name of the repository, not of the worktree folder. In a worktree, `git rev-parse --path-format=absolute --git-common-dir` shows the main one.
- In the branch name replace `/` with `-`.
- If the file exists, read it. Extend it if it comes from this same work, otherwise add a number to the new name.

## What

Only lessons about method:

1. **Environment**: constraints of system, hardware, network and tools, and how you got round them.
2. **Patterns**: architecture, tools and conventions that worked.
3. **Verification**: automated tests, ways to debug, dead ends to avoid.
4. **Coordination** between agents, worktrees and the user, including corrections the user made.

For each lesson: symptom, cause, fix. Keep exact commands, flags, error messages, versions and thresholds: they are the valuable part, and nobody can rebuild them later. Say how it was verified, or write "not verified".

Leave out:
- advice any agent already knows, such as "write tests" or "commit often";
- facts about this project alone, which belong in its own documents. If you find one that is missing there, tell the user;
- passwords, tokens, personal data and private material.

Be schematic and short. Ten real lessons beat forty obvious ones; if there are none, say so and write nothing.

If the start of the session has been summarised, details may be missing. Recover them from the commits, the project's notes or the session transcript, if you can read it. Do not fill gaps from memory.

## At the end

Give the full path of the file and the two or three most useful lessons. Do not paste the whole file in the chat.
