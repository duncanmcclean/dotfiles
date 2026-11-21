---
name: weekly-roundup
description: Draft my answer to Basecamp's weekly "what have you done this week?" check-in, from this week's Amp threads and Linear issues. Use when I ask for a "weekly roundup", "what did I do this week", "basecamp check-in" or similar.
---

Draft bullet points summarising what I worked on this week, for me to copy, tweak and post to Basecamp.

## Gather the week

### Amp threads

Run `scripts/digest.py`, from this skill's directory:

```sh
python3 <skill directory>/scripts/digest.py
```

It reads every Amp thread of mine that was active since Monday, and prints one block per thread: project, active time, branches, how many edits, commits and PRs it produced, my prompts, the thread's status and the agent's last reply. Pass `--since 2026-10-19` when I ask about a different week.

Threads an agent spawned (eg. a handed-off review) and brief threads with no changes are collapsed to one line each. They're there to count, not to summarise.

The project is the repository the thread started in. Threads that started in a bare workspace are named after the repository they mentioned most, so check their prompts before trusting it.

When a thread's purpose isn't clear from the digest, read the thread (the `Thread` line in the digest), or the PR/issue it links to.

### Linear

Using the Linear MCP, list the issues assigned to me that were updated since Monday, with their status, project and any linked PRs.

Linear fills in what the threads can't:

- Work I did without Amp, like an issue I moved to Done or In Review that no thread mentions.
- What a piece of work is called. When a thread links to a Linear issue, or its PR is attached to one, go by the issue's title and project rather than the thread's.
- Whether something is finished. "Started…" for issues still In Progress, plain past tense for ones that are Done.

An issue that only had its priority, labels or estimate changed isn't work. Skip it.

When the Linear MCP isn't connected, tell me, and carry on with the threads alone.

## Decide what made the cut

Keep my main things, the work that took real time or produced something:

- Changes that were committed, PR'd, merged or released.
- PR reviews, issue triage and releases.
- Investigations that mattered even without a code change, like looking into downtime, performance or a security report.

Leave out:

- Anything I only spent a few minutes on.
- Small, self-contained tweaks, like changing who's allowed to do something or pre-filling a field. Lump them into "Fixed a few smaller things" if there are a lot of them.
- Questions that didn't lead to changes.
- Housekeeping, like cleaning up branches or tweaking my dotfiles.
- Anything that isn't Statamic work, like my own addons.

Merge threads that were the same piece of work, eg. several threads on one branch, a fix and its follow-up, or everything under one Linear issue.

## Write it

Match the tone and shape of this past roundup:

```
- Dot Com
  - Fixed some Sentry errors
  - Got rid of an old controller for good 🚀
  - Planned out a frontend migration
  - Started migrating components over
  - Reworked how one of the listing pages is sorted
  - Added a form to the profile pages
- CMS
  - Reviewed a bunch of PRs
  - Fixed a couple of things
  - Added a Statamic User-Agent header to Outpost/API requests
  - Dealt with an invalid security issue
  - Investigated performance issues
  - Tagged a release
- SSG
  - Reviewed PRs
  - Tidied up GitHub Issues
  - Tagged a release
- Fixed a bug in Runway
- Merged & tagged a fix for SEO Pro
```

- One short line per item, past tense, in my voice. No PR numbers, issue identifiers, links or branch names.
- Name notable work specifically. Lump small, similar things together: "Reviewed a bunch of PRs", "Fixed a couple of things", "Fixed some Sentry errors".
- Group by project: each project is a top-level bullet, with its items as sub-bullets. Use the names we use at work, not repository names: `mouthnasium` is "Dot Com", `cms` is "CMS", `docs` is "Docs", `ssg` is "SSG", `seo-pro` is "SEO Pro". Title-case anything else.
- When I've only worked on CMS this week, skip the project bullets and give one flat list.
- A project with only one item doesn't get its own bullet. Put those items at the end as top-level bullets, naming the project in the line itself, eg. "Fixed a bug in Runway".
- Order projects by how much time I spent on them, most first. Within a project, order items by when I did them during the week, so it reads like a diary. Lumped items go where their work started.

Respond with just the roundup, so it's easy to copy. Then, separately, list anything you left out that I might want to add back.
