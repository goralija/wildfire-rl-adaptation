---
type: Agent Instructions
title: Gemini project entry point
---
# Project context

Follow [AGENTS.md](AGENTS.md). Read [index.md](index.md) and
[knowledge/project-context.md](knowledge/project-context.md), then the current
[STATUS](docs/STATUS.md), [NEXT_SESSION](docs/NEXT_SESSION.md) and task-specific links.
Current state lives in docs/STATUS.md and docs/NEXT_SESSION.md (latest: 2026-12-12,
ADR-077: TASK-051 finished, no primary benefit on the 65 held-out fires; ADR-078: the team's
plan is phases 1 (pre-register hybrid A and fine-tune B, build test set T2 with 187 fires) ->
2a -> 2b -> 3 synthesis -> 4 real TRAIN -> 5 VALIDATION once -> 6 TEST 2024 last, each phase
gated; see docs/research/ROADMAP_AFTER_TASK051.md and docs/research/TASK_051_HISTORY.md.
Next: phase 1. No run is active. PRs #30 -> #31 -> #32 -> #33 stay open (stacked).
TEST 2024 stays closed; VALIDATION only pre-registered; merges are Harun's.
See NEXT_SESSION.md
and the latest ADR for the current state.
Preserve the shared rules and knowledge maintenance workflow in AGENTS.md;
this file only routes the agent to the repository context.
