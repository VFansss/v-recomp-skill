# Working with coding agents

*Last reviewed: 2026-12-26.*

For agents working on these projects, often several at once, mostly on Windows. The last part explains how to turn finished sessions into lessons.

- [Shells on Windows](#shells-on-windows)
- [Editing files from scripts](#editing-files-from-scripts)
- [Several sessions, one repository](#several-sessions-one-repository)
- [Merging large branches](#merging-large-branches)
- [Working with the owner](#working-with-the-owner)
- [Acting outside the repository](#acting-outside-the-repository)
- [Handoff: collecting lessons from sessions](#handoff-collecting-lessons-from-sessions)
- [Making a skill visible to every agent](#making-a-skill-visible-to-every-agent)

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
| A server started with `&` keeps the tool call open | Wrap it in `timeout`, wait only for the PIDs of the tests, then stop the listener by its port: `netstat -ano \| grep ":PORT.*LISTENING"`, `taskkill //F //PID <pid>` |
| A command waits until the time limit | `py - <<E ... E </dev/null`: the last redirection wins and Python opens interactively. `python - <<E` in Git Bash also hung, cause unknown. Write the script to a file. `build.py` without arguments opens its menu: name a command |
| A failed command looks fine | `(time cmd) \| tail` returns the exit code of `tail`. For several at once: `(cmd >log 2>&1; echo "name $?") & ... wait` |
| `gh pr create --body` says "unknown arguments" | PowerShell 5.1 breaks double quotes inside arguments. Send the text on standard input: `@'...'@ \| gh pr create --title "..." --body-file -` |
| `pgrep: unknown option -- f` | The BusyBox of w64devkit comes first in `PATH` |
| Python imports break in one folder | A helper there has the name of a standard module, such as `dis.py` |

Do not hide the output of an installer behind `tail`: errors disappear with it. Check that what it should have installed exists.

## Editing files from scripts

- Make each replacement fail loudly: `assert s.count(old) == 1`.
- Some files have CRLF. Read with `newline=""`, convert to LF, edit, convert back. A pattern with `\n` otherwise finds nothing and reports no error.
- Run the tests right after the script, joined with `&&` to the commit. With `;` a broken test was once pushed.
- Never print hundreds of generated lines in the chat. Show counts and a few samples.
- **Never use `/tmp` for scripts and logs.** In Git Bash it is one folder for every session of the user, and agents choose the same short names: a script called `/tmp/ed.py` was replaced by another session, and running it again applied half of that session's edits here. Use the session's own folder, and read a script written earlier before running it again.
- Copying files into one flat folder loses those with the same name (`rules/quiz.json` and `rulesets/quiz.json`). Keep the relative paths, or use `git show HEAD:<path>`.
- Generators rewrite every output file, often only in the line endings. Keep the files with real changes and restore the others.
- Before deleting a folder, look at who else uses it, tests included.
- **Recover a file that was overwritten and not in git.** Claude Code keeps its transcripts: `grep -rl <file name> ~/.claude/projects`, then read from the JSONL lines of type `user` and `assistant` the text given to `Write` and `Edit`. Some lines have no `timestamp`. Write the result to a file. It is a rescue, not a backup.

## Several sessions, one repository

- One feature, one branch, one worktree. The main checkout stays where the owner or other sessions expect it.
- **A new worktree has no ignored files**: generated code, dependencies, `.references/`, local settings. The build may silently fall back to a slower mode. Read the mode it prints, and copy or regenerate what is needed. Before removing a worktree, save the ignored files that cannot be regenerated. Use large files such as the disc image from the main folder, by absolute path, without copying them.
- **"I do not see your changes"**: check first which folder the running server or application was started from.
- **The folder can change during the conversation.** It was clean at the start; later it held another session's changes, and the branch was switched under them because `git status` and `git switch` were in the same command. Read the status in a step of its own, or go straight to `git worktree add`. If it happens, save `git diff` before and after switching back, compare the two, and check at the end that the other session's work was committed.
- If foreign edits arrive in your files: `git worktree list` to see whether the other session has its own copy, sort the hunks of `git diff` by author, and take out only theirs.
- Other people's changes appear while you work. Do not revert them. Stage only your own paths, never `git add -A` when `git status` shows files you did not touch.
- `git add` with one wrong path adds **nothing**, and the next commit is half empty. Check with `git show --stat HEAD`.
- Builds, servers and tests that share an output folder disturb each other. Give one process the staging, or use separate folders and ports. A busy port may belong to somebody else's program: use another one, never kill it. Close only the browser tabs you opened.
- Many sessions on one computer slow everything down: a test of 36 s passed 100 s. Look at the list of processes before blaming the code, then repeat alone.
- **Look at the base before branching.** "From the main branch" was impossible in a project whose `master` had only the first commit. Start from `origin/<base>`, not from the local branch: a pull request publishes everything below it, and the local one had 13 commits not yet pushed. Check with `git log --oneline origin/<base>..<base>`. To repair: `git rebase --onto origin/<base> <base> <topic>`, then repeat build and checks.
- `git switch -c topic origin/master` makes `master` the upstream. Run `git branch --unset-upstream`.
- Will it merge? `git merge-tree --write-tree origin/master HEAD` answers without touching any file.
- A session file with counts, decisions and open questions lets work resume after the context is compacted. Keep its numbers current.
- Never delete the worktree the session is running in.
- **`git stash` is shared by all worktrees**: another session can apply or drop yours. Save unfinished work as a commit on your branch.

**Sharing `node_modules` with a worktree** on Windows: create a junction from PowerShell, `New-Item -ItemType Junction -Path <worktree>\node_modules -Target <main>\node_modules`. Before removing the worktree delete the link alone, `cmd /c rmdir "<worktree>\node_modules"`, then check that the original folder is still full. A recursive delete could follow the link.

**Worktrees managed by Orca:** `orca worktree current --json` identifies the current one; remove with `orca worktree rm --worktree branch:<name> --force --delete-branch --json`, only after checking for work not committed, then confirm with `git worktree list`. From a session that lives in that worktree it fails with `caller_session_in_target_workspace`, whatever the current folder: the user removes it from Orca, or another session does. `orca terminal create --worktree current --command "<command>" --keep-open --json` keeps a server alive between messages.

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

**Into a folder with uncommitted work:** compare `git -C <folder> status -s` with `git diff --name-only <base>..<branch>`. If no file is in both lists, `git merge --no-edit` leaves that work alone.

Look at the images a branch adds before committing the merge: screenshots can show private or original material.

## Working with the owner

- Answer the question first, yes or no, then the reasons.
- Prefer common conventions to inventions, and little process: no points, sprints or approval forms. A list of what is missing, then build, play, correct.
- Milestones are conditions to meet, without dates. Mark in the list who must do each item, the owner or the agent.
- A bug is closed with the commit **and** the test that would find it again.
- During work run the tests of what changed; the whole suite before merging. For texts and drawings the legal and Python checks are enough: in a new worktree the first C++ check compiles SDL3 too, about 6 minutes.
- Code needed twice moves to a shared place. It is not copied.
- "Yes, but..." is not permission to open the pull request: settle the "but" first.
- **Say how you understood the request.** Two wrong readings in one day were caught at once because the answer stated them.
- **"A, B or C?"** Look at the repository before answering: one of the three may already exist.
- **Say early how long a method takes, and offer the cheap one.** The owner decides whether a slow test is worth it, and what stays untested: write that down as open, not as solved.
- **Show pictures early and ask what looks wrong.** People see what tests miss: grainy metal had passed every check of speed, memory and crashes.
- **Ask for one thing to look at per line, with what to report.** A numbered list of seven came back answered point by point. "Approved" covers only what the owner could reach.
- **Show independent switches as a table.** "The permission also covers the ISO" was read as "the two are tied together"; a two-by-two table cleared it up at once.
- **"Is it reversible?" has three answers**: the same content, the same bytes, gone for good. Find out which one matters before going into detail.
- **A pasted plan or review may not fit.** It can be for another project, or describe a state already corrected. Compare it with the files and their dates, say the difference in the first answer, and keep the method.
- Claims in a report come from the files, not from memory. An order of dependencies written from memory was wrong: `grep` them.

## Acting outside the repository

- "Check the tag" does not mean "create the tag". Pushes, pull requests, secrets, tags and deployments need a request in the current conversation. If a message is ambiguous, prepare everything locally and ask.
- **"Open the pull request" does not mean "merge it".** An agent merged after its approval was refused, and the owner had to correct it.
- **Stay in this project.** A fault noticed in a sibling project is one line in the report. Do not offer to fix it, and do not open pull requests there unasked. Before calling something an improvement for it, check its own needs.
- If a command that creates something remote is interrupted, look at the actual state before repeating it.
- After a push, compare the pull request's `headRefOid` with your commit. It can lag for a few seconds.
- When a permission rule refuses a command, such as a recursive delete, do not look for another way to do the same thing. Give the user the exact command.
- Do not invent identifiers: email addresses, license links, permissions. Say that you could not verify them.
- Private material stays in a separate folder outside the repository, with its own `AGENTS.md`. The next agent then finds the rules without the public repository mentioning it.

## Handoff: collecting lessons from sessions

What an agent learns vanishes when its session ends. Two commands, installed together with this skill, save it:

| Step | Command | Where |
| --- | --- | --- |
| 1 | `/v-braindump` | In **each** session that did real work, before closing it. Writes one file outside the repository. Works in any project |
| 2 | `/v-recomp-learn` | Once, in any session. Reads all the files and updates this skill's source repository |

If they are not installed, their text is in the source repository under [`skills/commands/`](https://github.com/VFansss/v-recomp-skill/tree/master/skills/commands): paste it as a normal prompt. The files are deleted only after the user has seen the result and agrees.

## Making a skill visible to every agent

Skills installed with `npx skills` are already linked. For one written by hand in `~/.agents/skills/`, Claude Code needs a link:

```
cmd /c mklink /J "%USERPROFILE%\.claude\skills\<name>" "%USERPROFILE%\.agents\skills\<name>"
ln -sfn ~/.agents/skills/<name> ~/.claude/skills/<name>
```

The first line is for Windows, from the Command Prompt; in PowerShell write `$env:USERPROFILE` instead of `%USERPROFILE%`. Then check that `SKILL.md` can be read from both paths. For a skill that belongs to one project, do the same with `.agents/skills/` and `.claude/skills/` inside it.
