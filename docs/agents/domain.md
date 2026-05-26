# Domain docs

Some skills (`improve-codebase-architecture`, `diagnose`, `tdd`) read your domain documentation to understand the project better.

## Layout: Single-context

This project uses a **single-context** layout:

```
MsgBoard/
├── CONTEXT.md          ← Project domain language, terminology, concepts
├── docs/adr/           ← Architecture Decision Records
│   ├── 0001-*.md
│   └── 0002-*.md
└── ...
```

All domain knowledge lives at the repo root. If this grows into a monorepo with separate frontend/backend contexts, move to multi-context layout (see below).

## CONTEXT.md

This file documents the project's domain language — the terms, concepts, and mental model that the codebase embodies.

**What to include:**

- **Core entities:** "A User is...", "A Message is..."
- **Key workflows:** "A user creates a message by...", "Messages are stored in..."
- **Terminology:** Definitions of domain-specific terms used in code
- **Constraints:** Business rules, invariants, assumptions
- **Glossary:** One-line definitions of recurring terms

**Why skills use it:**

When you ask a skill to improve architecture or diagnose a bug, it reads `CONTEXT.md` to understand what the code is *supposed* to do, so it can spot misalignment or suggest better patterns.

**How to write it:**

- 1–3 pages, prose + bullet points (not exhaustive documentation)
- Written for a junior engineer unfamiliar with the codebase
- Links to ADRs when decisions are load-bearing

## docs/adr/

This directory stores Architecture Decision Records. Each file documents a significant decision and its tradeoffs.

**Naming:** `NNNN-decision-title.md` (e.g., `0001-use-postgres-for-messages.md`)

**Template:**

```markdown
# NNNN. Decision title

**Date:** YYYY-MM-DD  
**Status:** Accepted | Superseded by NNNN | Rejected

## Context

Why did we need to make this decision?

## Decision

What did we decide?

## Rationale

Why this choice over alternatives?

## Consequences

What are the tradeoffs and downstream effects?
```

**Why skills use it:**

When making architectural suggestions, skills check ADRs to avoid re-litigating past decisions.

## Multi-context layout (future reference)

If this becomes a monorepo with separate frontend/backend/etc., switch to multi-context:

```
MsgBoard/
├── CONTEXT-MAP.md      ← Index of contexts
├── docs/
│   ├── backend/
│   │   ├── CONTEXT.md
│   │   └── adr/
│   └── frontend/
│       ├── CONTEXT.md
│       └── adr/
```

Update `CONTEXT-MAP.md` to list each context and its path. Skills will look there for per-context documentation.

## Getting started

1. Create `CONTEXT.md` at the repo root — write 1–2 paragraphs about what MsgBoard does and its key entities
2. Create `docs/adr/` directory
3. When you make a significant architectural choice, add an ADR
4. Skills will read these automatically when you ask for help

No need to write ADRs retroactively; start with upcoming decisions.
