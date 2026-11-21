---
name: statamic-release
description: >-
  Prepare a Statamic release: create a `release` branch off the up-to-date
  default branch, and generate the changelog entry. Use when the user says
  "prepare a release", "start a release", "cut a release", or "do a statamic
  release". Only operates inside the statamic/cms repo. Stops before
  committing, pushing, tagging, or opening a PR.
---

# Statamic release

This skill has two phases, run at different times:

- **[Prepare](#phase-a-prepare-the-release)** — before the release exists.
  Branch + changelog.
- **[Clean up](#phase-b-clean-up-after-the-release)** — after the PR is merged
  and the release workflow has run. This is a follow-up only: use it when this
  skill already prepared that release earlier in the same session. Don't select
  this skill solely because an unrelated message says "pr merged", "released",
  "release tagged", or similar.

---

# Phase A: prepare the release

Gets the repo into a state where a release PR *could* be opened: a fresh
`release` branch, branched from the up-to-date default branch, with the new
version's entry written into `CHANGELOG.md`.

This phase deliberately stops before committing. The user reviews the changelog
diff, then commits and opens the PR themselves (or asks for `commit` /
`pull-request`). **Do not commit, push, tag, or open a PR** as part of
Phase A, even if the run went perfectly.

## 1. Guard: must be in statamic/cms

```bash
git remote -v
DEFAULT=$(gh repo view --json defaultBranchRef -q .defaultBranchRef.name)
git status --porcelain
```

- If no remote points to `statamic/cms`, **stop** — this skill only works there.
- Note that `master` in this repo is the *next major* branch, not the default.
  Trust `gh repo view`, not intuition.
- If the working tree is dirty, **stop and ask the user whether to continue**.
  The release branch would inherit those changes, and switching branches would
  carry them along.

## 2. Sync

```bash
git checkout "$DEFAULT"
git pull
git fetch origin --tags
```

Releases always start from the default branch. If `git pull` isn't a clean
fast-forward, **stop and tell the user** — don't merge or rebase around it.

Tags are needed: the release workflow tags a separate "Build assets" commit
that isn't an ancestor of the branch, so tags sit off-branch and don't come
down with a plain pull. Never use `--depth` — it makes the repo shallow.

## 3. Check no `release` branch exists yet

Both places. It's supposed to be cleaned up after each release, but might not
have been:

```bash
git branch --list release
git ls-remote --heads origin release
```

If **either** returns anything, **stop and ask the user what to do**. Don't
delete, reuse, reset, or branch off it. A leftover `release` branch usually
means a previous release is still in flight.

## 4. Create the branch

```bash
git checkout -b release
```

No `composer install` / `npm ci` — the changelog only needs `git` and `gh`.

## 5. Generate the changelog

Invoke the **`changelog`** skill (project-scoped — it lives in
`.claude/skills/changelog/` inside statamic/cms) and follow it in full. It knows
how to find the commits since the last tag, dedupe 5.x merges, categorize,
pick the version number, and insert the entry into `CHANGELOG.md`.

Don't reimplement or paraphrase its logic here — read and follow it.

If it refuses to run because of `disable-model-invocation`, tell the user; that
flag has to be off for this skill to chain it.

## 6. Report and stop

- Version number chosen, and why (minor if there were new features, else patch).
- Counts: entries under "What's new" / "What's fixed".
- Anything noteworthy from the changelog skill's own summary — commits skipped
  and why, titles reworded, judgment calls on categorization.
- Remind the user nothing is committed, and that the release branch and
  changelog diff are theirs to review.

## 7. Committing and opening the pull request

Only when the user says to:

- Commit and push the `release` branch.
- `CHANGELOG.md` gets its own commit, with the message `changelog`.
- Anything else is committed atomically.
- The pull request title matches previous release PRs:
  `[{major version line}] {version}`, eg. `[6.x] 6.30.1`.
- The pull request body takes one of two forms:
  - Only the changelog commit: `Changelog for {version}`.
  - Multiple commits: a bullet list, starting with `Changelog for {version}`,
    followed by the other items.

---

# Phase B: clean up after the release

Use this phase only as a follow-up to Phase A from the same session. A user
saying "pr merged", "released", "release tagged", or similar is not enough to
invoke this skill, since those messages commonly belong to another workflow.
In the release-session follow-up, they mean the release PR is in and the
**Create Release** workflow has been run manually. Verify that's actually true
before deleting anything.

## 1. Confirm the PR merged

```bash
gh pr view <n> --json number,title,state,mergedAt,mergeCommit
```

Find the PR with `gh pr list --state merged --limit 5 --search "head:release"` if
the number isn't in context. If it's still open or was closed unmerged, **stop
and say so** — nothing to clean up.

## 2. Confirm the release actually completed

Merging the PR does *not* release. `.github/workflows/release.yml` is
`workflow_dispatch` only — someone has to trigger it manually, with the version
as input, from the branch being released. So check the release itself, not just
the PR:

```bash
gh run list --workflow=release.yml --limit 3 --json displayTitle,status,conclusion,createdAt,url
gh release view v<version> --json tagName,createdAt,isLatest
```

- If the run is still `in_progress`, **wait or stop** — the tag isn't pushed
  until near the end. Don't clean up around a half-finished release.
- If the run `failure`d, or `gh release view` 404s, **stop and report**. The
  release branch may still be needed to retry.
- Only continue when the run concluded `success` **and** the release exists.

## 3. Delete the release branch

```bash
git checkout "$DEFAULT" && git branch -D release && git pull
```

`$DEFAULT` is the default branch from Phase A step 1 — don't assume `6.x`.
`-D` is a force delete, which is right here: the branch was merged via squash
or merge commit, so `-d` may not recognise it as merged.

## 4. Pull the tag down

Tags sit off-branch (the workflow tags a "Build assets" commit that isn't an
ancestor of the branch), so a plain pull won't bring it:

```bash
git fetch origin --tags
git tag --list 'v*' --sort=-v:refname | head -n1
```

Confirm the newest local tag is the version just released.

## 5. Check the remote branch is gone

GitHub usually auto-deletes `release` on merge, but a leftover remote branch
will block the *next* release at Phase A step 3:

```bash
git ls-remote --heads origin release
```

If it's still there, tell the user and ask before deleting it — don't delete a
remote branch unprompted.

## 6. Kick off documentation (minor releases only)

Only for a minor release (`vX.Y.0`). Patch releases (`vX.Y.Z`, Z > 0) don't
get documented — skip this step entirely for those.

Hand the documentation off to the `docs` project, named
`"<version>: document-release"`, and send it `/document-release`. Inside Solo,
that's a Solo agent in the `docs` project. In Amp, that's a new thread in the
`docs` project.

Don't wait for it to finish — it does its own research, commits, and opens a
PR independently. Just confirm it spawned and started.

## 7. Report

Version released, that the workflow succeeded, release branch deleted and tag
now local. If it was a minor release, note that `document-release` was kicked
off in the `docs` project.
