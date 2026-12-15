---
type: Agent Instructions
title: Rad na projektu
---
# Rad na projektu

**Aktuelno — 2026-12-13, ADR-079/080 (TASK-057):**
- Faze 1, 2a i 2b su završene. Hibrid A (`downwind` u 0 h, zatim v3 agent) i dotrening B su
  ocijenjeni na novom test skupu T2 (187 požara). **Nijedan od 4 primarna testa ne prolazi prag**:
  A +0,89 / +0,60 pp, B +0,64 / +0,19 pp na B=2 / B=4.
- Opisno su A i B bolji od `downwind` na 57–63% požara (svih 10 seedova A iznad), a B ne dodaje
  ništa preko A. Faza 3 je gotova ([izvještaj](docs/research/FINAL_REPORT_SYNTHETIC.md), grafikoni i
  poster u `reports/figures/`); faza 4 traži izričitu odluku tima.
- Kod: `src/wildfire_rl/hybrid.py`, `scripts/run_task057_hybrid.py`; lanac PR-ova #30 → #34 spojen u `main` 2026-12-14.
- **TASK-007 (RQ-002 / H2, 2026-12-15, ADR-081/082, PR #35):** na T3 (187 požara) agent dotreniran s
  težinom zone gubi ~4 pp manje zone od kontrole bez težine na B=2 i B=4 (Holm p 0,0002, H2
  podržana), bez mjerljive cijene u ukupnoj šteti; pravilo `toward_zone` čuva zonu ~12 pp više.
  Samo simulator i sintetička zona. Sljedeće (odluka tima): faza 4 (stvarni TRAIN).
- **Završna faza (2026-12-15, grana f/task-052-real-fires):** program u
  docs/research/FINAL_PHASE_PLAN.md, ADR-083 prijedlog; ništa nije pokrenuto; odluke D1–D7 prije koda.

**Ranije — 2026-12-12, ADR-077/078:**
- TASK-051 je završen; na 65 eval požara nijedan primarni test ne prolazi.
- Plan tima je u [ROADMAP_AFTER_TASK051](docs/research/ROADMAP_AFTER_TASK051.md): faza 1
  (preregistracija hibrida A i dotreninga B i novi test skup T2 od 187 požara) → 2a → 2b → 3
  sinteza → 4 stvarni TRAIN → 5 VALIDATION jednom → 6 TEST 2024 na kraju. Svaka faza ima uslov
  prelaska.
- Cijela historija je u [TASK_051_HISTORY](docs/research/TASK_051_HISTORY.md). Stanje i koraci:
[STATUS](docs/STATUS.md), [NEXT_SESSION](docs/NEXT_SESSION.md); povratak:
[TASK_051_RESTORE_V2](docs/research/TASK_051_RESTORE_V2.md) i tag `task051-v3-beats-downwind`.
Dugi poslovi: najviše 4 procesa (3 radnika i koordinator), niži prioritet procesa, uz najavu
trajanja. Na Windowsu treba `core.autocrlf false` za hash testove.

Repo je OKF 0.2 knowledge bundle. Na početku sesije pročitaj [index.md](index.md),
[projektni kontekst](knowledge/project-context.md), [STATUS](docs/STATUS.md),
[NEXT_SESSION](docs/NEXT_SESSION.md) i najnovije [odluke](docs/specs/DECISION_RECORDS.md).
Zatim koristi [mapu zadataka/koda](knowledge/code-map.md) za relevantne izvore i testove.
Korisnikove direktne upute imaju prednost; kasniji ADR može zamijeniti raniji.

**Trajna pravila iz ranijih faza.** Rezultati ADR-022–028 su nevažeći (ADR-029, greška u
gridMET uzorkovanju) i ne citiraju se kao nalazi; PR-ovi #3–#5 su u `main`-u samo kao
historija. Ponovljeni SimFire nalazi su ADR-031 (gate PASS, WAF 0.10 / ROS 1.0, nije fizička
validacija) i ADR-032 (PPO se ne razlikuje od nasumične linije ni od heuristike).
TEST 2024 ostaje zatvoren; VALIDATION samo uz preregistraciju. TASK-012/CFSDS/Cell2Fire je
historijski odvojeni pravac.
Runtime PASS nije dokaz fizičke validacije ili RL prednosti. Čuvaj ovu razliku u sažecima.

Održavanje znanja: [maintenance](knowledge/maintenance.md), format:
[OKF profil](knowledge/okf-format.md). Novi `.md` koncept dobija YAML `type` i vezu iz
najbližeg `index.md`; ne izmišljati sources, generated/verified ili ljudsku potvrdu.
CI checker provjerava strukturu/linkove, ne istinitost naučnih nalaza.

- Radi u izdvojenom task worktreeu; sačuvaj tuđe izmjene.
- Worktree-i ovog projekta idu u `.worktrees/` glavnog klona, prema
  [workspace rasporedu](knowledge/workspace-layout.md). Prvo provjeri `git worktree list`;
  nastavi u odgovarajućem postojećem worktreeu. `.local/` je ignorisan radni prostor.
- Prije implementacije navedi pretpostavke i provjerljivi cilj; promjene drži malim.
- Činjenice, pretpostavke i prijedloge označi odvojeno. Uz vanjski nalaz navedi izvor i datum.
- Sintetički pilot ne prikazuj kao Cell2Fire, fizički validiran simulator ili istraživački rezultat.
- Za budžet, štetu, maske i statistiku dodaj test prije promjene ponašanja.
- Za oba agenta koristi iste scenarije, budžete, vremenski horizont i dostupne informacije.
- Ne prekidaj epizodu kada nestane budžeta. No-op mora ostati dostupan.
- Čuvaj kumulativnu štetu; tretirana prethodno zapaljena ćelija ostaje opožarena.
- Ne učitavaj neprovjerene pickle/torch checkpointove izvan izolovanog environmenta.
- Ne commituj privatnu prepisku, emailove, `.venv`, vanjski repo, velike mape ili težine.
- Dugi poslovi na Harunovom računaru: najviše 4 procesa uz `nice -n 19`, uz najavu trajanja
  (Harunova uputa, 2026-11-10; sa 7 procesa računar se preoptereti).
- Ne pokreći plaćeni compute, dugo treniranje, globalne instalacije, push/merge ili cloud deploy
  bez odgovarajućeg korisničkog naloga. Kratki lokalni testovi su normalni dio rada.
- Prije predaje pokreni `PYTHONPATH=src python3 -m unittest discover -s tests -v` i smoke CLI.
- Ažuriraj STATUS, NEXT_SESSION, odluke i experiment log nakon značajnog pomaka.
- Ažuriraj i root log/index kad se znanje mijenja; pokreni
  `python3 scripts/validate_knowledge.py --strict` uz requirements/knowledge.txt.
- Nemoj automatski raspoređivati posao članovima tima niti slati poruke profesorima.
