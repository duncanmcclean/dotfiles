---
name: addon-release
description: Tag a new version of an existing Statamic addon. Creates a `release` branch, generates the changelog entry, opens the release PR, waits for the user to merge it, then triggers the "Create Release" workflow, watches it finish and tidies up the branch and tag. Use when the user says "prepare a release", "cut a release", "tag a release" or similar. Also use "pr merged" or "released" to resume from the merge if the session was lost. Only for Statamic addon repositories — never for statamic/cms.
---

Please follow the steps below when releasing a Statamic addon. It's one flow: you prepare the release, I merge the PR, you take it from there.

Merging the PR is mine to do. Never merge it yourself, even if everything went perfectly. Once I've merged it, that's the go signal: trigger the release workflow without checking with me.

If the session was lost partway through and I say "pr merged" or "released", pick up at step 9. Find the PR with `gh pr list --state all --limit 5 --search "head:release"` and work out how far things got before doing anything.

## 1. Check where we are

```sh
git remote -v
gh repo view --json defaultBranchRef -q .defaultBranchRef.name
git branch --show-current
git status --porcelain
```

- If a remote points to `statamic/cms`, stop. Core releases have their own process — the `statamic-release` skill, when you have it.
- Trust `gh repo view` for the default branch. In some repos `master` is the next major version, not the default.
- If the working tree is dirty, stop and ask me whether to continue. The release branch would inherit those changes, and switching branches would carry them along.
- If the current branch isn't the default branch, check it out. Releases always start from the default branch.

Remember the default branch. It's the branch the release workflow runs against later.

## 2. Sync with the remote

```sh
git pull
git fetch origin --tags
```

Tags need fetching separately. The release workflow tags a separate "Build assets" commit which isn't an ancestor of the branch, so tags sit off-branch and don't come down with a plain pull.

If `git pull` isn't a clean fast-forward, stop and tell me. Don't merge or rebase around it.

## 3. Delete any leftover `release` branch

Check locally and on the remote:

```sh
git branch --list release
git ls-remote --heads origin release
```

A leftover `release` branch is a stale one from the last release that never got cleaned up. Delete it without asking and carry on. Never reuse, reset or branch off it.

```sh
git branch -D release
git push origin --delete release
```

Only run whichever of those applies. Mention in the final report that a stale branch was deleted.

## 4. Create the branch

```sh
git checkout -b release
```

## 5. Generate the changelog

Follow the `changelog` skill in full, preferring the project's own `changelog` skill if it has one. It knows how to find the commits since the last tag, categorise them, pick the version number and insert the entry into `CHANGELOG.md`. Don't reimplement its logic here.

If it refuses to run because of `disable-model-invocation`, tell me. That flag needs to be off for this skill to chain it.

## 6. Commit and push

The changelog should be the only change. If `git status --porcelain` shows anything else, stop and ask rather than committing it.

```sh
git add CHANGELOG.md
git commit -m "changelog"
git push -u origin release
```

## 7. Open the pull request

Open the PR directly with the `gh` CLI. Don't use the `pull-request` skill, it's for a different kind of PR.

- The title is the version number, eg. `6.1.0`, with no leading `v`.
- Some repositories prefix PR titles with the version branch, eg. `[6.x] 6.1.0`. Check the most recent PRs with `gh pr list --limit 5 --json title` and match them.
- The body is exactly `Changelog for 6.1.0`. Don't link individual issues or PRs, don't reproduce the changelog and don't add anything else. The diff is the description.

```sh
gh pr create --title "[6.x] 6.1.0" --body "Changelog for 6.1.0"
```

## 8. Hand over and wait for the merge

Tell me:

- The link to the pull request.
- The version number chosen and why (minor if there were new features, otherwise patch).
- How many entries went under "What's new" and "What's fixed".
- Anything noteworthy from the changelog skill's own summary, like commits it skipped or titles it reworded.
- That you're watching the PR and will trigger the release as soon as I merge it.

Then check the PR's state every minute or so, rather than in a sleep loop. Inside Solo, use a repeating timer. In Amp, follow the `building-schedules` skill to give this thread a recurring check. Either way, it needs to survive however long I take to review. Make each check self-contained, since it arrives as a fresh turn:

> Check the state of PR #123 in statamic/some-addon with `gh pr view 123 --repo statamic/some-addon --json state -q .state`. If it's still open, do nothing. Otherwise, cancel this timer (or remove this schedule) and carry on from step 8 of the `addon-release` skill.

- `MERGED` means go. Carry on to step 9.
- `CLOSED` means I've abandoned the release. Cancel the timer or schedule, tell me, and don't touch the branch.

If you can't set either, tell me to say "pr merged" once I've merged it, and stop there.

## 9. Trigger the release workflow

Merging the PR doesn't release anything. The release workflow is `.github/workflows/release.yaml` or `release.yml`, whichever exists. It's `workflow_dispatch` only, so trigger it against the default branch with the version as input:

```sh
gh workflow run <workflow-file> --ref <default-branch> -f version=<version>
```

The version has no `v` prefix, the workflow adds it. Before triggering, check a run isn't already in flight from a previous attempt:

```sh
gh run list --workflow=<workflow-file> --limit 3 --json displayTitle,status,conclusion,createdAt,url
```

If the newest run is queued or in progress and was created after the merge, don't trigger a second one. Watch that one instead.

## 10. Watch the workflow

The run takes a few seconds to appear after dispatching:

```sh
sleep 10
gh run list --workflow=<workflow-file> --limit 1 --json databaseId,status,url -q '.[0]'
```

Then watch it. Builds can take several minutes, so inside Solo, set a timer rather than a foreground command that might time out:

> Check release run <run-id> in statamic/some-addon with `gh run view <run-id> --repo statamic/some-addon --json status,conclusion`. If it hasn't completed, set another 1 minute timer with this same message. Otherwise, carry on from step 10 of the `addon-release` skill.

Outside Solo:

```sh
gh run watch <run-id> --exit-status
```

If the command times out before the run finishes, run it again. Once it's done, check the conclusion with `gh run view <run-id> --json status,conclusion`.

- If the conclusion is anything other than `success`, stop. Link the run, pull the failed step's log with `gh run view <run-id> --log-failed` and tell me what went wrong. Leave the `release` branch alone, it may be needed to retry.
- Only continue once the run succeeded.

## 11. Confirm the release exists

```sh
gh release view v<version> --json tagName,createdAt,isLatest
```

If it can't find the release, stop and tell me even though the run says it succeeded.

## 12. Delete the release branch

```sh
git checkout <default-branch> && git branch -D release && git pull
```

`-D` is needed because the branch was squash-merged, so `-d` won't recognise it as merged.

## 13. Pull the tag down

Tags sit off-branch, so the pull above won't bring it:

```sh
git fetch origin --tags
git tag --list 'v*' --sort=-v:refname | head -n1
```

Confirm the newest local tag is the version just released.

## 14. Check the remote branch is gone

GitHub usually deletes `release` on merge, but a leftover remote branch will block the next release:

```sh
git ls-remote --heads origin release
```

If it's still there, delete it with `git push origin --delete release` and carry on.

## 15. Report back

The version released, a link to the release and the workflow run, that the branch has been deleted, that the tag is now local, and which branch I'm on now.
