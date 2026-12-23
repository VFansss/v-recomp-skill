# Working with coding agents

*Last reviewed: 2026-12-23.*

For agents working on these projects, often several at once, mostly on Windows. The last part is a set of prompts for turning finished sessions into lessons.

- [Shells on Windows](#shells-on-windows)
- [Editing files from scripts](#editing-files-from-scripts)
- [Several sessions, one repository](#several-sessions-one-repository)
- [Merging large branches](#merging-large-branches)
- [Acting outside the repository](#acting-outside-the-repository)
- [Handoff: collecting lessons from sessions](#handoff-collecting-lessons-from-sessions)

## Shells on Windows

| Symptom | Cause and fix |
| --- | --- |
| `&&` is a syntax error | Windows PowerShell 5.1. Use `; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }` |
| `python` opens the Store or is not found | Use `py` |
| npm, npx or rea blocked by the execution policy | Call the `.cmd`: `npm.cmd`, `npx.cmd`, `rea.cmd` |
| `git apply` or `git am` rejects a patch | `>` in PowerShell 5.1 writes UTF-16. Use `git diff --output=<file>`, or `git format-patch` for `git am` |
| Every line of a file shows as changed | Python wrote CRLF. Pass `newline="\n"`, and `ensure_ascii=False` for JSON with accents |
| Heredoc breaks, or `\\n` becomes a real new line | Quotes and backslashes in a long heredoc. Write the script to a file, then run it |
| `/c` turns into `C:/` in a command | Git Bash converts paths in arguments. Run that command from PowerShell |
| A `/c/...` path is not found inside a script | The opposite: Git Bash does not convert inside code. Use `C:/...` or pass it as an argument |
| `UnicodeEncodeError` printing Japanese | Console code page. `sys.stdout.reconfigure(encoding="utf-8")`; `py -I` ignores `PYTHONIOENCODING` |
| Python download fails on certificates | `curl.exe -sSL` |
| Background command shows no output | `\| tail` prints only at the end. Write everything to a file |
| A server started by the agent is gone in the next message | It ended with the tool call. Use a persistent terminal or a background task |

Do not hide the output of an installer behind `tail`: errors disappear with it. Check that what it should have installed exists.

## Editing files from scripts

- Make each replacement fail loudly: `assert s.count(old) == 1`.
- Some files have CRLF. Read with `newline=""`, convert to LF, edit, convert back. A pattern with `\n` otherwise finds nothing and reports no error.
- Run the tests right after the script, joined with `&&` to the commit. With `;` a broken test was once pushed.
- Never print hundreds of generated lines in the chat. Show counts and a few samples.

## Several sessions, one repository

- One feature, one branch, one worktree. The main checkout stays where the owner or other sessions expect it.
- **A new worktree has no ignored files**: generated code, dependencies, `.references/`, local settings. The build may silently fall back to a slower mode. Read the mode it prints, and copy or regenerate what is needed. Before removing a worktree, save the ignored files that cannot be regenerated.
- **"I do not see your changes"**: check first which folder the running server or application was started from.
- Other people's changes appear while you work. Do not revert them. Stage only your own paths, never `git add -A` when `git status` shows files you did not touch.
- `git add` with one wrong path adds **nothing**, and the next commit is half empty. Check with `git show --stat HEAD`.
- Builds, servers and tests that share an output folder disturb each other. Give one process the staging, or use separate folders and ports. Close only the browser tabs you opened.
- `git switch -c topic origin/master` makes `master` the upstream. Run `git branch --unset-upstream`.
- Will it merge? `git merge-tree --write-tree origin/master HEAD` answers without touching any file.
- A session file with counts, decisions and open questions lets work resume after the context is compacted. Keep its numbers current.
- Never delete the worktree the session is running in.

**Sharing `node_modules` with a worktree** on Windows: create a junction from PowerShell, `New-Item -ItemType Junction -Path <worktree>\node_modules -Target <main>\node_modules`. Before removing the worktree delete the link alone, `cmd /c rmdir "<worktree>\node_modules"`, then check that the original folder is still full. A recursive delete could follow the link.

**Worktrees managed by Orca:** `orca worktree current --json` identifies the current one; remove with `orca worktree rm --worktree branch:<name> --force --delete-branch --json`, only after checking for work not committed, then confirm with `git worktree list`. `orca terminal create --worktree current --command "<command>" --keep-open --json` keeps a server alive between messages.

## Merging large branches

1. Ask which branch to merge into when the source was started from another unmerged branch: it would bring all of those commits along.
2. Compare the files changed on both sides. Two features can clash without a textual conflict, for example by taking the same menu row.
3. `git merge --no-ff --no-commit <branch>`, then `git diff --name-only --diff-filter=U`.
4. Where the other branch redesigned a file, take its version and reapply only your later changes: `git diff <merge-base> HEAD -- <file>`.
5. Look for what Git cannot see:
   - a field removed on one side and still present in data added on the other;
   - an `id` used by the scripts and no longer in the HTML;
   - a file list, such as the site's contents, that lacks new files.
6. Install new dependencies, run the whole suite, then commit.

Look at the images a branch adds before committing the merge: screenshots can show private or original material.

## Acting outside the repository

- "Check the tag" does not mean "create the tag". Pushes, pull requests, secrets, tags and deployments need a request in the current conversation. If a message is ambiguous, prepare everything locally and ask.
- If a command that creates something remote is interrupted, look at the actual state before repeating it.
- After a push, compare the pull request's `headRefOid` with your commit. It can lag for a few seconds.
- When a permission rule refuses a command, such as a recursive delete, do not look for another way to do the same thing. Give the user the exact command.
- Do not invent identifiers: email addresses, license links, permissions. Say that you could not verify them.
- Private material stays in a separate folder outside the repository, with its own `AGENTS.md`. The next agent then finds the rules without the public repository mentioning it.

## Handoff: collecting lessons from sessions

Agents learn things that vanish when the session ends. Before closing worktrees, collect them in three steps. Prompts work in any language; replace `<...>`.

### 1. To each agent, in its own worktree

```text
Do not modify the repository. Create <temp folder>/handoffs/<project>/ and write
handoff_<branch or role>.md there, with ONLY lessons about method from this session:

- constraints of environment, hardware and infrastructure, and how you got round them;
- architecture patterns, tools and conventions that worked;
- verification: automated tests, debugging strategies, dead ends to avoid;
- rules for coordinating agents and worktrees.

Schematic, concise, reusable. Leave out generic software or Git advice. Keep concrete,
non-obvious rules, real platform and toolchain bugs, and patterns you verified, with
exact commands, error messages, versions and thresholds. Mark what you did not verify.
No passwords, tokens or personal data.
```

`<temp folder>` is for example `C:\temp` on Windows or `/tmp` elsewhere. `/tmp` may be emptied at restart.

### 2. To one agent, which reads them all

If the lessons are about recomps and ports, they go into this skill:

```text
Use the v-recomp skill. Read every file in <temp folder>/handoffs/ and bring what is
useful to other projects into the skill's source repository, following "Keeping this
skill current".

- Compare each point with what the skill already says. Extend or correct the existing
  text; do not add a second version. If two sources disagree, check before choosing.
- Keep commands, flags, thresholds and error messages exactly as written.
- Leave out project names, local paths, private material and generic advice.
- At the end, go through the handoffs again point by point: added, already present,
  or left out and why.
- Do not delete the handoffs. Show me the result and ask first.
```

For another subject, ask for a separate skill instead: `~/.agents/skills/<name>/` with a `SKILL.md` of at most 130 lines (name, description, cross-cutting rules, and when to read each reference) and two to four files by topic in `references/`. The same rules apply.

A handoff is evidence from one session, not truth. Repeat cheap checks, and prefer current code to a number in a note.

### 3. Make a skill visible to every agent

Skills installed with `npx skills` are already linked. For one written by hand in `~/.agents/skills/`, Claude Code needs a link:

```
cmd /c mklink /J "%USERPROFILE%\.claude\skills\<name>" "%USERPROFILE%\.agents\skills\<name>"
ln -sfn ~/.agents/skills/<name> ~/.claude/skills/<name>
```

The first line is for Windows, from the Command Prompt; in PowerShell write `$env:USERPROFILE` instead of `%USERPROFILE%`. Then check that `SKILL.md` can be read from both paths. For a skill that belongs to one project, do the same with `.agents/skills/` and `.claude/skills/` inside it.
