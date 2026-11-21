---
name: tower
description: Open a Git repository in Tower.app. Use when the user says "open in tower", "open this in tower" or "tower".
---

Open a repository in Tower.app.

## Which directory

Use the path the user gave. Otherwise, use the root of the repository you're working in:

```sh
git rev-parse --show-toplevel
```

## Opening it

```sh
gittower "/absolute/path/to/repo"
```
