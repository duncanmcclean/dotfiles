---
name: security-advisory
description: Draft, edit and publish GitHub security advisories in my common format, and keep the fix's branch, commits, PR and changelog entry vague until the advisory is out. Use when the user gives you a security report or advisory link to fix, or says "draft an advisory", "write up the advisory", "publish the advisory" or similar. Only for public repositories — never for private ones.
---

Please follow the rules below when dealing with a security issue: fixing it quietly, then writing it up in an advisory once the fix is out.

This only applies to public repositories. Check with `gh repo view --json visibility --jq .visibility`. If the repository is private, disregard this skill entirely: fix the issue like any other bug, with normal branch names, commits and PR descriptions, and no advisory.

Publishing is mine to decide. Never publish an advisory, or request a CVE, until I've read the draft and told you to publish it. Me approving the fix, merging the PR or releasing it doesn't count.

## Keep the fix quiet

Everything public about the fix is written before most sites have updated, so none of it should help someone work out the issue. That covers the branch name, commit messages, the PR's title and description, and the changelog entry.

Describe the change, not why it was needed:

- Say what the code does now. Leave out what could go wrong before, who could trigger it and how to reproduce it.
- Don't use words like "security", "vulnerability", "exploit" or "attacker".
- Don't link or mention the report, the advisory or the reporter.
- Skip the "This was happening because..." paragraph from the `pull-request` skill.

Bad:

```md
Prevent customers from viewing other customers' orders

This pull request fixes a vulnerability where visiting the checkout without a cart would show another customer's order confirmation page.
```

Good:

```md
Avoid matching orders when cart has no ID

This pull request fixes an issue where `Cart::order()` could return the wrong order for carts that haven't been saved yet.

This PR fixes it by returning `null` from `Cart::order()` when the cart has no ID, and using it in `CreateOrderFromCart`.
```

Even better, when there's a way to say it in a single line:

```md
Harden order matching at checkout

This pull request hardens how checkout matches carts to existing orders.
```

The detail goes in the advisory instead.

## 1. Find the advisory

Check whether the repository already has an advisory for this issue. Privately reported ones sit in `triage`, ones I've started sit in `draft`:

```sh
gh api "repos/{owner}/{repo}/security-advisories?state=triage" --jq '.[] | {ghsa_id, summary, html_url}'
gh api "repos/{owner}/{repo}/security-advisories?state=draft" --jq '.[] | {ghsa_id, summary, html_url}'
```

- If the report I gave you was a link to an advisory, that's the one. Read it with `gh api repos/{owner}/{repo}/security-advisories/<ghsa-id>`.
- If one exists, edit it (step 3). Reporters write their own titles and descriptions, usually with reproduction steps, so rewrite both to match the format below.
- If there isn't one, create it (step 3).
- When several fixes went out together, each issue gets its own advisory.

## 2. Gather the details

- **Package**: the ecosystem and name from `composer.json` (`composer`) or `package.json` (`npm`).
- **Patched version**: the release the fix shipped in. Find it with `gh release list --limit 5` and confirm the fix's commit is in it. If the fix hasn't been released yet, use the version it'll go out in and ask me if that isn't obvious.
- **Vulnerable versions**: everything before the patched version, eg. `<= 1.18.0`. When the issue was introduced partway through, start the range there, eg. `>= 1.12.0, <= 1.18.0`.
- **Multiple release lines**: when the fix was backported, eg. to `5.x` and `6.x` of statamic/cms, add an entry per line: `>= 6.0.0, <= 6.3.1` patched in `6.3.2`, and `<= 5.73.0` patched in `5.73.1`.
- **Severity**: a CVSS 3.1 vector, scored on what's realistically possible. Tell me how you scored it.
- **CWE**: add one when it clearly fits, otherwise leave it empty.
- **Credit**: the person who reported it, as `reporter`. Privately reported advisories already credit them, so keep it. If I haven't said who reported it, ask me rather than guessing.

## 3. Write the advisory

### Title

A short, plain sentence about what could happen. No version numbers and no "Fix ...".

- Checkout without a cart could expose another customer's order
- Payment amount not verified against order total in Mollie and Stripe gateways
- Digital product downloads available for unpaid orders

### Description

```md
### Impact

Visiting a checkout URL without a cart could redirect to the order confirmation page of another customer's order, exposing their personal information.

Only sites with orders that aren't linked to a cart are affected, such as orders migrated from Simple Commerce or created programmatically.

### Patches

This has been fixed in 1.18.1. Checkout no longer matches existing orders when there isn't a cart.
```

- **Impact** opens with what someone could do and what it'd cost the site, in a paragraph or two. Write it for a site owner deciding how urgently to update, not for a developer reading the diff.
- It closes with who's affected: "Only sites ... are affected." or "All sites are affected." If custom code needs changing too, eg. custom payment gateways, say what they should do here.
- **Patches** starts with "This has been fixed in `<version>`.", followed by a sentence on what happens now.
- Only those two headings. No reproduction steps, payloads, proof of concepts or links to the PR.

### Saving it

Pass the JSON through a quoted heredoc so backticks and newlines survive. To create one:

```sh
gh api repos/{owner}/{repo}/security-advisories --method POST --input - <<'EOF'
{
  "summary": "Checkout without a cart could expose another customer's order",
  "description": "### Impact\n\n...\n\n### Patches\n\n...",
  "cvss_vector_string": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N",
  "cwe_ids": [],
  "vulnerabilities": [
    {
      "package": { "ecosystem": "composer", "name": "duncanmcclean/statamic-cargo" },
      "vulnerable_version_range": "<= 1.18.0",
      "patched_versions": "1.18.1"
    }
  ],
  "credits": [{ "login": "octocat", "type": "reporter" }]
}
EOF
```

New advisories are created as drafts. To edit an existing one, send the fields that are changing with `--method PATCH` to `repos/{owner}/{repo}/security-advisories/<ghsa-id>`. For one in `triage`, include `"state": "draft"` to accept the report.

## 4. Hand over for review

Tell me:

- The link to the draft (`html_url`).
- The title and description, in a fenced code block.
- The affected and patched versions, severity (and how you scored it), CWE and credit.
- For an existing advisory, what you changed.
- Whether the patched version has been released yet.

Then stop and wait. If I ask for changes, re-read the advisory first, since I may have edited it on GitHub, then update it and show me again.

## 5. Publish

Only once I've told you to publish it.

Check the patched version is actually out. If it isn't, stop and tell me, an advisory should never go out before its fix:

```sh
gh release view v<version> --json tagName,publishedAt
```

Request the CVE, then publish:

```sh
gh api repos/{owner}/{repo}/security-advisories/<ghsa-id>/cve --method POST
gh api repos/{owner}/{repo}/security-advisories/<ghsa-id> --method PATCH -f state=published
```

Skip the CVE request when the advisory already has a `cve_id`. If the request fails, tell me and don't publish, so I can decide whether to go ahead without one.

Give me the link to the published advisory. GitHub reviews CVE requests itself, so the ID can take a few days to show up.
