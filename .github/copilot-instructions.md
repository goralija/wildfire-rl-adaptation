---
type: Agent Instructions
title: GitHub Copilot project entry point
---
# Project context

Read and follow [AGENTS.md](../AGENTS.md), then [index.md](../index.md),
[project context](../knowledge/project-context.md), [STATUS](../docs/STATUS.md)
and [NEXT_SESSION](../docs/NEXT_SESSION.md). Follow task-specific links before edits.
Current state lives in docs/STATUS.md and docs/NEXT_SESSION.md (latest: 2026-12-12,
ADR-077: TASK-051 finished, no primary benefit on the 65 held-out fires; ADR-078: the team's
plan is phases 1 (pre-register hybrid A and fine-tune B, build test set T2 with 187 fires) ->
2a -> 2b -> 3 synthesis -> 4 real TRAIN -> 5 VALIDATION once -> 6 TEST 2024 last, each phase
gated; see docs/research/ROADMAP_AFTER_TASK051.md and docs/research/TASK_051_HISTORY.md.
Phases 1, 2a and 2b done (ADR-079/080, TASK-057): on the new test set T2 (187 fires) neither
hybrid A (downwind at 0 h, then the v3 agent) nor fine-tune B passes the pre-registered threshold
(A +0.89/+0.60 pp, B +0.64/+0.19 pp at B=2/4); both beat downwind on 57-63% of fires
(descriptive); B adds nothing over A. Phase 3 done (docs/research/FINAL_REPORT_SYNTHETIC.md, figures and poster in reports/figures/).
2026-12-14: PRs #30 -> #34 merged into main in order. RQ-002 / H2 (priority areas, TASK-007) is recorded
as open (docs/research/PROJECT_REMAINING_WORK.md). Next: two independent team decisions, phase 4 (real
TRAIN, needs an explicit reason) and TASK-007. No run is active. New work branches from main.
TEST 2024 stays closed; VALIDATION only pre-registered; merges are Harun's.
The synthetic pilot and legacy runtime verification
are not evidence of RL advantage or physical validation. Save decisions/evidence using
the shared AGENTS rules and [maintenance workflow](../knowledge/maintenance.md).
