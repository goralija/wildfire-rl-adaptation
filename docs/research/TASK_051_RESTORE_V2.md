---
type: Playbook
title: "TASK-051 — tačka povratka v2: agent na nivou `downwind` (2026-12-09)"
description: "Kako se vratiti na stanje ADR-075 (postavka S2, učenik K1, 20.000 odluka), u kojem agent dostiže najbolje fiksno pravilo: tag, config, checkpointi, rezultati i komande."
status: current
sources:
  - resource: /configs/frozen/task-051-budget-learning-v2.json
  - resource: /reports/synthetic/task-051-learncheck-v2.json
  - resource: /reports/synthetic/task-051-signal-check-v1.json
  - resource: /docs/specs/DECISION_RECORDS.md
---
# Tačka povratka v2: agent na nivou `downwind`

Ovo je stanje u kojem je agent prvi put jasno naučio: ~2× više od slučajnog izbora i izjednačen
s najboljim fiksnim pravilom. Korisnik je 2026-12-09 tražio da se ono sačuva, da mu se možemo
vratiti ako kasniji pokušaji (ADR-076 i dalje) ne uspiju.

## Šta je to stanje

| | Vrijednost |
|---|---|
| **Git tag** | `task051-v2-downwind-level` → commit `61e56b8` |
| **Odluke** | ADR-074 (provjera signala, izbor S2), ADR-075 (plan v2), ADR-075 dopuna (rezultat) |
| **Config** | `configs/frozen/task-051-budget-learning-v2.json`, sha256 `043941befbb526f1…` |
| **Okruženje** | `DispatchLineEnv(crew="dozer", standoff=7, trend_features=True)`, `dispatch-line-v3`, 82 vrijednosti |
| **Učenik** | MaskablePPO K1: lr 3e-4, n_steps 128, batch 32, 10 epoha, clip 0,2, ent 0,01, mreža 64×64 |
| **Dužina** | 20.000 odluka osnova (B=2), 5.000 fine-tune |
| **Uzorak** | isti kao run-1; sha256 `sample-train.pkl` `4d5c347c…`, `sample-eval.pkl` `bf692137…`, `sample.pkl` `e355621a…` |

**Rezultat provjere učenja v2** (TRAIN slučajevi 0–119, B=2;
[izvještaj](../../reports/synthetic/task-051-learncheck-v2.json)):

| Politika | Saved |
|---|---:|
| base-0 / base-1 / base-2 | 14,04% / 13,64% / 13,17% |
| `downwind` (izabran na slučajevima 120–375) | 13,97% |
| slučajni izbor | 7,44% |

## Gdje su istrenirani modeli

- **Original:** `.local/task-051/run-2/` (checkpointi, poslovi, logovi, uzorak).
- **Rezervna kopija:** `.local/backups/task-051-v2-downwind-level/`, s `MANIFEST.sha256`.
  Sadrži checkpointe, `jobs/*.json`, logove, `learncheck-v2.json` i config.

| Checkpoint | sha256 |
|---|---|
| `seed0-base.zip` | `45440810af22bbb4…` |
| `seed1-base.zip` | `34cd690b6de8ef6b…` |
| `seed2-base.zip` | `8628e8d3297821a4…` |

Checkpointi se učitavaju samo poslije provjere hasha (`budget_learning.load_model`).

## Kako se vratiti

1. **Kod:** u novom worktreeu, `git worktree add ../task-051-v2 task051-v2-downwind-level`.
2. **Modeli:** ako je `.local/task-051/run-2/` izgubljen:
   - kopirati `checkpoints/`, `jobs/` i `logs/` iz rezervne kopije u novi `run-2`;
   - kopirati fajlove uzorka iz `run-1` (isti hashovi kao gore);
   - zapisati `config.sha256` iz rezervne kopije.
   Runner tada `base-0..2` smatra gotovim.
3. **Puni run v2** iz worktreea taga, u korisnikovom terminalu:

```powershell
$env:PYTHONPATH='src'; $env:PYTHONWARNINGS='ignore'
$py='C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\rl-venv\Scripts\python.exe'
& $py -u scripts/run_task051_budget_learning.py --config configs/frozen/task-051-budget-learning-v2.json --out C:/Users/Korisnik/Desktop/wildfire-rl-adaptation/.local/task-051/run-2 --workers 3
```

Provjera učenja v2 nije prošla po kriteriju iz ADR-075. Puni run iz ovog stanja zato traži
novi ADR koji to otvoreno bilježi, na primjer da je cilj pitanje C2 s kompetentnim osnovnim
agentom.
