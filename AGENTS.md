---
type: Agent Instructions
title: Rad na projektu
---
# Rad na projektu

**Stanje nakon ADR-085.** Svih šest faza iz ADR-078 je završeno.
- Na prvom testu ocijenjeno je 56 od 65 početnih požara. Na T2 nijedan od četiri primarna
  testa nije prošao prag. H1 nije potvrđena.
- Na T3 je H2 podržana za P u odnosu na K. Gubitak sintetičke zone manji je za oko 4 pp
  na oba budžeta. Pravilo `toward_zone` izgubilo je oko 12 pp manje zone od P.
- U simulatoru s početnim stanjima iz FEDS-a hibrid A prošao je razvojnu provjeru na TRAIN-u.
  VALIDATION 2023 i TEST 2024 ocijenjeni su po jednom. Na B=2 potvrđena je neinferiornost
  prema `downwind` u granici 2 pp. Prednost nije potvrđena.
- Za pregled koristi [dnevnik eksperimenata](docs/research/EXPERIMENT_LOG.md) i
  [završni izvještaj](docs/research/FINAL_REPORT.md).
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
