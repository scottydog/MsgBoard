# Issue tracker: GitHub

Issues for this project live on GitHub.

## Repository

- **URL:** https://github.com/scottydog/MsgBoard
- **CLI:** Uses `gh` (GitHub CLI)

## How skills interact with issues

Skills like `to-issues`, `triage`, `to-prd`, and `qa` use the `gh` CLI to:

- **List issues:** `gh issue list --json title,body,labels,state`
- **Create issues:** `gh issue create --title "..." --body "..."`
- **Update issues:** `gh issue edit <number> --add-label label1 --remove-label label2`
- **View issue details:** `gh issue view <number>`

## Setup

Ensure the `gh` CLI is installed and authenticated:

```bash
gh auth login
```

If you haven't pushed this repo to GitHub yet, push it first:

```bash
git remote add origin https://github.com/scottydog/MsgBoard.git
git push -u origin main
```

Then skills can read and write issues.

## Labels

The canonical triage labels (see `docs/agents/triage-labels.md`) map to standard GitHub labels:

- `needs-triage` — issue needs maintainer evaluation
- `needs-info` — waiting on reporter for more information
- `ready-for-agent` — fully specified, ready for AFK agent pickup
- `ready-for-human` — ready for human implementation
- `wontfix` — will not be actioned

When you first run a skill that creates issues, it will create these labels in GitHub if they don't exist.
