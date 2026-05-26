# Triage labels

This project uses five canonical labels to move issues through a triage state machine.

## Label vocabulary

| Label | Meaning | Used by |
|-------|---------|---------|
| `needs-triage` | Maintainer needs to evaluate this issue | triage skill (initial state) |
| `needs-info` | Waiting on reporter for more information | triage skill (holding state) |
| `ready-for-agent` | Fully specified, ready for an AFK agent to pick up | triage skill → agent skills |
| `ready-for-human` | Ready for human implementation | triage skill → human reviewer |
| `wontfix` | Will not be actioned | triage skill (terminal state) |

## How triage uses these

When an issue arrives, the `triage` skill:

1. Starts with `needs-triage`
2. Asks maintainer questions (or routed to `needs-info` if waiting on reporter)
3. Marks `ready-for-agent` (if automatable) or `ready-for-human` (if not)
4. Marks `wontfix` if the issue won't be addressed

## Customization

If your team uses different label names, update this table and the GitHub labels to match. Skills will use the names defined here.

**Note:** All labels are case-sensitive and whitespace-sensitive in GitHub. Ensure consistency.
