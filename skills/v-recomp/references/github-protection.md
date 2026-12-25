# GitHub protections

Principle: prevent accidents, never lock out the owner. Nothing irreversible.

## What to enable

| Protection | How | Owner can bypass |
| --- | --- | --- |
| No force-push to `master`, no deletion of it | Import `master-no-force-push-or-delete.json` | No, but the ruleset can be switched off |
| Pull request required to change `master` | Import `master-require-pr.json` | Yes, for small things such as a README fix |
| Only the owner creates `v*` tags | Import `release-tags-owner-only.json` | Yes, that is the point |
| Pushes containing recognised secrets are refused | GitHub feature, one switch | Yes, GitHub asks for a reason |

The files are in `assets/optional/rulesets/`. The rulesets give the bypass to the repository admin role.

## The owner enables them by hand

There is deliberately no script for this: it would be more code to maintain for a few clicks per project. Give the owner these steps, with the full path of each JSON file:

1. **Settings → Rules → Rulesets → New ruleset → Import a ruleset**, once per file, then **Create**.
2. **Settings → Advanced Security → Secret Protection**: enable it and **Push protection**. The menu name changes now and then; search the settings page for "push protection".

If the owner explicitly asks an agent to do step 1, `gh api -X POST repos/<owner>/<repo>/rulesets --input <file>` imports the same files. Then read the effective rules again, as below. Keep the two rulesets separate: only the pull request rule has a bypass.

Rulesets and push protection are free on public repositories. On private ones they can require a paid plan: say so and remind the owner when the repository becomes public.

## Be persistent

Protections left for later are forgotten, so keep asking. Check the current state, which only reads:

```
gh api repos/<owner>/<repo>/rulesets --jq '.[].name'
gh api repos/<owner>/<repo> --jq '.security_and_analysis.secret_scanning_push_protection.status'
```

To see what really applies to a branch, whatever its rulesets are called: `gh api repos/<owner>/<repo>/rules/branches/<branch>`. Take the branch name from `gh repo view <owner>/<repo> --json defaultBranchRef`, not from habit.

The API may say that the current user can bypass a rule while `git push` is still refused: `gh` and `git` can use different credentials.

Do this when the GitHub repository is created, when it becomes public, and before every release. If something is missing, say exactly what and repeat the steps, each time, until it is enabled. Stop only if the owner explicitly declines it; record that in `docs/LEARNINGS.md` so nobody asks again.

## Agents and the bypass

Agents usually run with the owner's account, so GitHub lets them bypass everything too. The rulesets do not stop an agent; this rule does. Without an explicit request from the owner for that specific action, an agent never:
- pushes directly to `master` or merges a pull request, least of all with failing CI. "Open the pull request, approve it" is not permission to merge. The approval itself fails with `Can not approve your own pull request`, because agents run as its author: say so and wait;
- creates, moves or deletes a `v*` tag, or deletes a release;
- changes or disables a protection.

## Decided against

Do not propose these again unless the owner brings them up.

| Option | Why not |
| --- | --- |
| **Immutable releases** (GitHub setting) | Irreversible. Once published, the tag name can never be reused, even after deleting the release or recreating the repository. One mistake burns a version number for good. The sign is `GH013 ... Cannot create ref due to creations being restricted` even with every ruleset off: release the next patch version instead |
| Ruleset making `v*` tags immutable | Turns fixing a wrong tag into a settings detour |
| Green CI required to merge | Not enforced. Look at CI before merging anyway |
| Mandatory approval by another person | There is one maintainer |
