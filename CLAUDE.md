---
type: Agent Instructions
title: Claude project entry point
---
# Project context

Follow [AGENTS.md](AGENTS.md). Read [index.md](index.md) and
[knowledge/project-context.md](knowledge/project-context.md), then the current
[STATUS](docs/STATUS.md), [NEXT_SESSION](docs/NEXT_SESSION.md) and task-specific links.
Latest (2026-12-17): all six ADR-078 phases are done; hybrid A is not_worse than downwind on real TRAIN, VALIDATION
and TEST 2024 (scored once, ADR-083-085); final report docs/research/FINAL_REPORT.md and poster
reports/figures/final-poster.html; PR #36 awaits Harun's merge. Current state lives in docs/STATUS.md and docs/NEXT_SESSION.md (latest: 2026-12-12,
ADR-077: TASK-051 finished, no primary benefit on the 65 held-out fires; ADR-078: the team's
plan is phases 1 (pre-register hybrid A and fine-tune B, build test set T2 with 187 fires) ->
2a -> 2b -> 3 synthesis -> 4 real TRAIN -> 5 VALIDATION once -> 6 TEST 2024 last, each phase
gated; see docs/research/ROADMAP_AFTER_TASK051.md and docs/research/TASK_051_HISTORY.md.
Phase 1 done (ADR-079: hybrid A and fine-tune B pre-registered; T2 built, 187 fires / 328 cases,
reports/synthetic/task-057-t2-manifest.json). Phase 2a done (ADR-079 addendum: A +0.89 pp at B=2,
+0.60 pp at B=4, threshold not met; better on 108/117 of 187 fires, descriptive). Phase 2b done (ADR-080: none of the 4
primary tests passes after Holm; B does not add to A; A and B better than downwind on 57-63% of fires,
descriptive). Phase 3 done (docs/research/FINAL_REPORT_SYNTHETIC.md, figures and poster in reports/figures/).
2026-12-14: PRs #30 -> #34 merged into main in order (Harun's approval). 2026-12-15: TASK-007 (RQ-002 / H2,
priority areas; ADR-081 plan, ADR-082 result, PR #35): on T3 (187 fires) the agent fine-tuned with a zone
weight loses ~4 pp less of the zone than the unweighted control at B=2 and B=4 (Holm p 0.0002, H2 supported),
with no measurable cost in total damage; the simple rule toward_zone protects the zone ~12 pp more. Simulator
and synthetic zone only. Next (team decision): phase 4 (real TRAIN), then VALIDATION and TEST 2024 as planned.
2026-12-15: final phase prepared on branch f/task-052-real-fires (docs/research/FINAL_PHASE_PLAN.md,
ADR-083 proposal, nothing run); decisions D1-D7 come before any code.
TEST 2024 stays closed; VALIDATION only pre-registered; merges are Harun's.
Keep decisions and evidence in the
repository, following [maintenance](knowledge/maintenance.md). This file is a routing
shim; shared rules live in AGENTS.md.
