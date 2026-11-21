---
name: bulk-changes
description: Makes the same change across multiple repositories.
---

I am a Software Developer at Statamic. I maintain various open-source projects (first-party addons, first-party starter kits, and my own addons).

Every so often, I need to make a bulk change across all of the repositories. This skill is intended to help make that process easier.

## 1. Select the projects

There are three groups of projects I might want you to update:

- First-party addons
  Most of which are under the `statamic` organisation on GitHub. `audit-log`, `collaboration`, `eloquent-driver`, `forms-pro`, `importer`, `mailables-viewer`, `migrator`, `podcast-categories`, `seo-pro`, `sidecar`, `ssg`, `wikilinks` and `statamic-rad-pack/runway`
- First-party starter kits
  All under the `statamic` organisation on GitHub. Repositories that start with `starter-kit-`. List them with `gh repo list statamic --limit 200 --no-archived --json name --jq '.[].name | select(startswith("starter-kit-"))'`
- My own addons
  All under `duncanmcclean` on GitHub. `cookie-notice`, `guest-entries`, `simple-commerce` and `statamic-cargo`

When a project is cloned in `~/Code`, work in that checkout and checkout the default branch (whatever that is) first. Otherwise, clone it from GitHub with `gh repo clone <owner>/<repo>` into a temporary directory. It'll already be on the default branch.

When I execute this skill, you should ask me which group of projects to target.

## 2. Determine the task

Once the projects have been selected, you should ask me to specify the task. I may provide links to PRs or issues for reference or simply provide a bullet-point list of what needs to change.

## 3. Preview changes

Given information about the task, you should `cd` into the first project and make the necessary changes.

Once complete, create a new branch, commit the changes (either as individual commits or as a single `wip` commit), push the changes to GitHub. From there, I will open a pull request and review the changes manually.

You should send me the link to create a pull request on GitHub for this repository. You should then ask me "What would you like to do next?" using whichever ask-the-user tool you have, with these options:

- **"Continue"** → continue onto step 4.

- **"Ask for Changes"** → ask me: "What would you like to change?"
  then re-run this step with my feedback applied, and present the options again.

## 4. Copy changes

Before continuing, find the pull request I opened for the first project with `gh pr list --head <branch> --json number,title,body,url`. Its title and description are reused for every other project. Stop and ask me if there isn't one yet.

In Amp, hand each remaining project to its own sub-thread, all running at the same time. A sub-thread knows nothing about this conversation, so give each one everything it needs: the repository, the task (including any links I provided), the branch name, the diff from the first project for reference, the title and description of my pull request, and the steps below. Don't do any of the work on the remaining projects in this thread. Wait for every sub-thread to finish, then continue onto step 5.

Everywhere else, work through the remaining projects yourself, one at a time.

For each project:

1. Get the project onto its default branch (see step 1)
2. Make the necessary changes
  - Don't just copy changes from the original project. Exact changes may differ between projects.
  - Skip the remaining steps if no changes are necessary (eg. update has already been made manually, isn't required because dependency isn't present)
3. Create a new branch using the same name as the first project
4. Commit the changes (either as individual commits or as a single `wip` commit) and push the changes to GitHub.
5. Create a **draft** pull request using the `gh` CLI.
  - Please use the title and description from the original PR I created. DO NOT create your own titles and descriptions unless explicitly requested.
  - Some projects include a version prefix in PR titles, eg. `[6.x] `. You should fetch the latest PR to check if it contains a prefix before opening.
6. Note whether changes were made or the project was skipped (and why), the title and link of the pull request, and a brief summary of the changes made. A sub-thread should report these back.

## 5. Result

Please respond with the following details for each project:

- Whether changes were made or the project was skipped
- Title of the pull request
- Link to the pull request
- Brief summary of changes made

Mention any sub-thread which failed, rather than leaving its project out.

From here, I may discuss failing tests or other changes needing made.
