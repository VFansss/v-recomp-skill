# Branches, CI, releases and versioning

## Branching strategy

- `master` is always releasable. Work happens on `feature/*`, `fix/*` or `docs/*` branches and arrives through pull requests.
- `vX.Y.Z` tags are placed on `master` commits.
- The owner may push small changes, such as a README fix, straight to `master`. The changelog still picks them up. Agents do it only when asked.

A long-lived branch such as `dev` or `release/1.x` is acceptable when it solves a real problem, for example maintaining an old release while `master` moves on, or integrating several features that cannot ship separately. It needs both a stated reason and the owner's explicit request. Agents never introduce one on their own. When adopted, record the reason in `docs/LEARNINGS.md` and update `AGENTS.md`, workflow triggers, the tag check and the rulesets together, because all of them assume `master`.

## Changelog

The release workflow joins two lists:

1. GitHub's generated notes: merged pull requests and new contributors.
2. `build.py project release-notes <tag>`: whatever reached `master` without a pull request since the previous tag, grouped by Conventional Commit type, including branches merged locally.

It recognises pull requests by GitHub's default subjects, `Merge pull request #N` and `title (#N)`. Use merge or squash and keep those subjects: a rebase merge leaves neither, so its commits appear in both lists.

## Workflows

| Workflow | Trigger | Result |
| --- | --- | --- |
| `ci.yml` (scaffolded) | Push to any branch | Hygiene, then build and tests on Windows, Linux, macOS |
| `deploy-web.yml` (optional) | CI green on `master` | Publishes the site CI already built |
| `release.yml` (optional) | `v*` tag | Gate, packages, GitHub Release with checksums. Desktop is Windows only until the owner wants more: see [linux-macos.md](linux-macos.md) |

Copy the optional ones from `assets/optional/workflows/` to `.github/workflows/` when there is something to ship.

### Jobs

Workflows are named `CI`, `Deploy Web` and `Release`. Job IDs are verb-object and mean the same thing in every project:

| ID | Visible name | Workflow |
| --- | --- | --- |
| `check-ci` | Check - CI | CI: game-data check and Python tests |
| `check-release` | Check - Release | Release: game-data check, tag matches `VERSION`, commit on `master` |
| `build-desktop` | Build - Windows x64, Build - Linux x64, Build - macOS ARM64 | CI; Release with Windows only by default |
| `build-android` | Build - Android | CI, Release |
| `build-web` | Build - Web | CI |
| `deploy-web` | Deploy - Web | Deploy Web |
| `publish-release` | Publish - Release | Release |

**Extending the names.** When a project needs another job, append tags to the closest base name:

`<verb>-<target>[-<platform>][-<type>]`, or any other `-<tag>` that says what is different.

| Need | ID | Visible name |
| --- | --- | --- |
| Desktop build for Linux on ARM | `build-desktop-linux-arm64` | Build - Linux ARM64 |
| Debug APK next to the release one | `build-android-debug` | Build - Android Debug |
| Second web build with threads | `build-web-threads` | Build - Web Threads |
| Nightly check of links | `check-links` | Check - Links |

- Lowercase words joined by hyphens, general to specific. The visible name is `Verb - Target Tags`, with the verb set apart so lists scan easily. Desktop builds show the OS and architecture instead of the word "Desktop".
- The usual variant keeps the plain name. Add a tag only for what tells two jobs apart, never as a description: `build-android`, not `build-android-arm64-jit-apk`.
- Reuse the verbs `check`, `build`, `deploy`, `publish`. Add a verb only when none fits.
- Same steps with different values: use a matrix, as `build-desktop` does. Different steps: use a separate tagged job.
- Uploaded artifacts follow the same tags.

### Legal check

The search for game data is a step with "legal check" in its name, so its result is visible at a glance. It runs in three places, because each sees different files:

1. First step of `check-ci` and `check-release`, on the repository. If it fails, no build starts.
2. In each build job, on what that job produced, before the upload. For desktop, `build.py build windows` and its siblings do it.
3. In `publish-release`, on the final downloaded packages.

It is a step rather than a job because it takes seconds and already blocks everything after it. See [legal.md](legal.md) for the rules it applies.

### How many jobs

One job per platform, plus one fast check in front. Every job starts a clean machine and repeats checkout and setup, so a split must pay for itself. Split when the work needs another OS, benefits from running in parallel, needs different permissions or secrets, or should be retried alone. Otherwise add a step to an existing job: lint, unit tests and packaging of the same build belong together.

### Principles

- Workflows call `build.py`; logic does not live in YAML.
- `permissions: contents: read` by default, widened only on the job that publishes.
- Deploy the artifact that was tested, do not rebuild it. Several small steps are welcome: build jobs upload their files, a later job downloads, checks and publishes them. `needs` orders jobs in one workflow; `workflow_run` with the `run-id` of the first one links two workflows.
- A platform that does not work yet may be marked `continue-on-error`, with a comment saying what is broken. Do not list it as supported meanwhile.
- Before adding workflows, check that each action is at its current major version. GitHub retires old Node runtimes, and versions copied from an older project are often behind.
- Pin the Emscripten version. `latest` breaks builds with no change in the repository.
- Pass tags and branch names through `env`, never interpolate them inside `run`.
- Do not trigger on both `push` to every branch and `pull_request`: each push to an open pull request would run twice. On private repositories Windows and above all macOS minutes cost several times the Linux ones.
- `actions/checkout` fetches one commit and no tags. Use `fetch-depth: 0` where history or tags are needed.
- A new job may be `continue-on-error` until its first green run; remove it in the same pull request.
- Test the release script without publishing: run it in a temporary folder with small fake packages and a fake `gh`, and check that every download link matches a real file name.
- Check a workflow's syntax before pushing: `npx --yes js-yaml@4.1.0 .github/workflows/<file>.yml`.

### Reading failures

| Symptom | Cause and fix |
| --- | --- |
| Job "cancelled" after a second, "configuration not supported" | GitHub retired that runner image (it happened with `macos-14`). Use a current one |
| `gh run view --log-failed` refuses while other jobs run | `gh api repos/<owner>/<repo>/actions/jobs/<id>/logs --allow-escape-sequences` |
| Green check, but on older code | Compare `gh run view <id> --json headSha,conclusion` with the last commit. To wait for the right run: `gh run list --workflow <file> --commit $(git rev-parse HEAD) --limit 1 --json databaseId,url`, then `gh run watch <id> --exit-status`. A push that changes only ignored paths, such as Markdown, may start none |
| Pages refuses a deploy from `refs/pull/N/merge` | A `pull_request` run that starts just after the merge sees `github.ref` as `master`. Deploy only when `github.event_name` is not `pull_request` |
| Pages refuses a deploy from another branch | The `github-pages` environment lists the branches it accepts. Changing it is the owner's decision |
| `deploy-pages`: "No artifacts named github-pages", right after a successful upload | GitHub lists a new artifact a few seconds late. Wait until the API lists it, as `deploy-web.yml` does; re-running the failed job also works |
| Published site still shows the old version | First check that the deploy of this commit has finished: it starts after CI, and the runs all have the same name. Pages also lets browsers keep a page for 10 minutes. Then look for the version inside the published script, or compare the hash of the `.wasm` |

When builds get slow, add ccache and a dependency-source cache as in smashset-forever's `.github/actions/`.

## Web job

`deploy-web.yml` expects this job in `ci.yml`, adjusted to the project's preset and output folder:

```yaml
  build-web:
    name: Build - Web
    needs: check-ci
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: ./.github/actions/setup-build
      - uses: emscripten-core/setup-emsdk@4528d102f7230f0e7b276855c01ea1159be0e984  # v16
        with:
          version: "7.0.1"  # keep equal to the version in BUILDING.md
      - name: Build
        run: python build.py build web
      - name: Legal check (no game data in the site)
        run: python build.py check legal dist/web
      - uses: actions/upload-artifact@v7
        if: github.ref == 'refs/heads/master'
        with:
          name: web-site
          path: dist/web
          if-no-files-found: error
```

`setup-emsdk` belongs to Emscripten's own organisation. Its old name, `mymindstorm/setup-emsdk`, works only because GitHub redirects it. The commit is written in full because a tag can be moved to other code.

`build web` puts only the files to publish in `dist/web/`; never upload a folder of `build/`. In a job that uploads packages, name the folder of the command (`dist/windows/*.zip`): with `dist/*/*.zip` the artifact keeps the subfolders. In the repository settings, Pages must use "GitHub Actions" as its source; with the owner's agreement, `gh api -X POST repos/<owner>/<repo>/pages -f build_type=workflow` does it. On private repositories Pages needs a paid plan.

## Versioning

`VERSION` holds `MAJOR.MINOR.PATCH[-prerelease]`. CMake, Android, the UI and the tag check all read it.
- Feature branch merged: minor + 1, patch 0. Fix: patch + 1. Major: only the owner, by hand.
- Android `versionCode` is computed from it and must always increase.
- **Two branches can choose the same number**, and Git sees no conflict because the line is equal. It happened in hell2k with two parallel sessions. Before opening a pull request: `git fetch`, `git show origin/master:VERSION`. The first one merged keeps the number, and the owner decides the next.
- After merging, correct the notes that name a version: "until 1.4.0" was wrong once another branch had shipped as 1.4.0.
- Development builds should show the commit too (`1.2.0+abc1234`, plus `.dirty` with uncommitted changes), so bug reports identify the build. Compute it at **build** time with a custom target that rewrites its header only when the text changes: computed at configure time, it stays at an old commit. Without Git, use the plain version.

## Releasing

**Say which steps publish.** Merging to `master` deploys the site; the apps need a tag. So a change that all versions must share, such as a server address, reaches the site first.

Only when the owner asks:
1. Bump `VERSION` through a pull request.
2. On the merged `master` commit: `py build.py chain check-all`, then `py build.py project check-version vX.Y.Z`.
3. `git tag vX.Y.Z && git push origin vX.Y.Z`.

The workflow refuses a tag that does not match `VERSION` or is not on `master`. A `-rc.1` style suffix publishes a pre-release.

If a release went wrong, prefer fixing it and releasing the next patch once people may have downloaded it. If it is minutes old or never published, the owner may decide to reuse the version: delete the release and the tag, then tag again. An agent does this only on explicit request.

Start the notes with which file to download for each platform, and that the player's own copy is needed.

## Repository page

A repository without these looks abandoned and is hard to find. Complete them before making it public or announcing a release.

| Item | How |
| --- | --- |
| Description | One sentence: what it is and which game |
| Website | The Pages URL, once the web build is live |
| Topics | `recomp`, `recompilation`, `preservation`, the original platform (`psp`), the technologies used (`sdl3`, `wasm`, `android`) |
| Social preview | `media/social-preview.png`, 1280×640, under 1 MB, original artwork |

**Donations, if the owner wants them:** `.github/FUNDING.yml` with `custom: ["<link>"]`, plus the *Sponsorships* box in the repository settings: without it the file does nothing. The button appears once the file is on `master`. Say in the README, and next to the link on the site, that donations fund the project's own code only, give no game content in return, and have no connection with the game's rights holders.

The first three can be set from the terminal, after the owner agrees with the text:

```
gh repo edit <owner>/<repo> --description "..." --homepage "https://..." --add-topic recomp,recompilation
```

The social preview has no API. Prepare the image, then ask the owner to upload it in **Settings → General → Social preview**. As with the protections, keep reminding them until this returns `true`:

```
gh api graphql -f query='{repository(owner:"<owner>",name:"<repo>"){usesCustomOpenGraphImage}}' --jq .data.repository.usesCustomOpenGraphImage
```

Keep the image source (SVG) in `media/` and render it with a headless browser, as described in hell2k's `media/README.md`.

## Repository protection

See [github-protection.md](github-protection.md). Check it before every release.
