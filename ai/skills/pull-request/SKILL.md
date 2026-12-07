---
name: pull-request
description: Write pull request descriptions that sound like they were written by Duncan.
---

Please write a pull request description using the rules below. Whether you open the pull request for me is covered at the end.

# Before opening a PR
Before drafting a pull request description, please ensure that a non-default branch is being used and that all relevant changes have been committed and pushed up to the remote.

# Duncan's Guide to Authoring Pull Requests
Most pull requests will follow this format:

```md
This pull request fixes an issue where `cmd+k` to open the Bard link stack conflicts with `mod+k` to open the Command Palette.

This PR fixes it by opening the link stack when text is selected and opening the Command Palette when it's not.

Fixes #...
```

* Descriptions should always start with "This pull request ..." and go on to say fixes/implements/refactors/removes.
* When referring back to the PR (like mentioning another thing it does), refer to it with short-hand, like "This PR also ...".


## Bug fixes
When describing a bug fix, please use a similar format to the following:

```
This pull request fixes an issue where...

This was happening because...

This PR fixes it by...
```

When a PR contains multiple fixes (>= 3), please add bullet points for each fix.

```
* Fixes issue where...
   * This was happening because...
   * I've fixed it by...
* Fixes issue where...
   * This was happening because...
   * I've fixed it by...
   * Closes #...
```


## UI changes
When the pull request fixes a UI bug or changes something substantial in the UI, please leave space for screenshots.

If it's a new thing, we just need a single "Screenshots" heading:

```
## Screenshots

TODO: Screenshot(s)
```

Or, if it's changing an existing UI element, provide both "Before" and "After" screenshots.

```
## Before

TODO: Screenshot(s)

## After

TODO: Screenshot(s)
```

In Amp, please fill in the screenshots yourself (I know you don't think you can, but I've seen you do it before and I believe in you!). Upload them to Amp and embed the resulting URLs. Never create a branch, or commit them to the repository, just to host them. Everywhere else, take the screenshots yourself, either with the `claude-in-chrome` or `run` skill — "before" from the base branch, "after" from this branch. Never switch branches with uncommitted changes.

If you're unable to upload the screenshot(s) youself, please save them somewhere accessible (eg. `~/Downloads/pr-screenshots/before.png`) and provide the full paths so they can be added to the PR.


## Major changes
When a pull request contains major changes (eg. a new feature), feel free to add sections to provide context about different parts of the change. Especially if they add APIs for developers to hook into, or introduce a behaviour change.

When it comes time to document the feature, it would be nice if it was as simple as "copy and pasting" the PR description, so please keep that case in mind.


## Security fixes
When the pull request fixes a security issue in a public repository, follow the "Keep the fix quiet" section of the `security-advisory` skill. Describe the change, not why it was needed.


## Referencing issues/PRs
When necessary, you may reference GitHub issues or pull requests, like so:

```
Fixes #...
Closes #...
Related: #...
Caused by #...
```

* Use `Fixes` when the PR is a bug fix and fixes a bug.
* Use `Closes` when the PR is adding a new feature, or makes a behavioural change.
* Use `Related:` when referencing a GitHub discussion, or another PR on a similar topic.
* Use `Caused by` when referencing a PR which has directly caused the issue this PR is fixing.

Do **not** combine references on the same line. Each reference should live on its own line.

From time to time, you may need to reference issues/PRs from other repositories, in this case, you should provide the repository name:

```
Fixes statamic/eloquent-driver#...
```

When the PR description uses headings, a separator should be added between the end of the "content" and the references, like this:

```
Blah.
Blah.

## Before

![]()

## After

![]()

---

Fixes #...
Fixes #...
```

Please leave a new line both before/after the separator (`---`), as per the example above.

DO NOT add the `---` unless the PR description contains headings.

## AI credit

Do NOT include a credit string (`Generated with Claude Code` or similar) anywhere in the PR description.

## Amp thread

In Amp, the link to the Amp thread always goes on the very last line of the description, after any references, with a blank line before it:

```
This pull request fixes an issue where...

Fixes #...

Amp thread: https://ampcode.com/threads/T-...
```

Never put it anywhere else, like the top of the description or between paragraphs. When the PR description uses headings, it goes below the separator (`---`), which is needed even when there are no references.

## After completing the task

In Amp, open the pull request straight away (see "Opening the pull request" below). Don't show me the description first and don't ask whether to open it — I'll ask when I want to review one. Once it's open, reply with the PR link and nothing else.

Everywhere else — or when I've asked to see, check or review the description before it goes up — this happens in two separate steps. The description must be sitting in the conversation, where I can read it, **before** you ask me anything.

### Step 1: show me the description

Reply with the full description in a fenced code block and nothing else — no question, no tool call. End your turn there.

Do not skip this because the description "will be visible in the question". It won't be. I review the description here, not in a prompt.

### Step 2: ask what to do with it

Only once the description has been sent, ask me "What would you like to do?" using whichever ask-the-user tool you have (`AskUserQuestion` in Claude Code, `request_user_input` in Codex, `ask_user_input_v0` in Solo). If you have none, ask in plain text and wait for my answer. Offer these single-select options:

- "Open Pull Request"
- "Copy to Clipboard"

Handle my selection as follows:

- **"Open Pull Request"** → open it as described below.
- **"Copy to Clipboard"** → copy the raw description with `pbcopy`, using a quoted heredoc (`pbcopy <<'CLIPBOARD'`) so quotes, backticks and dollar signs survive.

### Opening the pull request

Run `gh pr create`, populating the title and body from the description. Pass the body through a quoted heredoc so backticks reach GitHub untouched — never escape them as `` \` ``:

```bash
gh pr create --title "..." --body-file - <<'EOF'
...
EOF
```

Some repositories I contribute to prefix PR titles with the version branch, eg. `[6.x] `. Check the most recent PRs with `gh pr list --limit 5 --json title` and match them. If the current branch is the default branch, warn me first.
