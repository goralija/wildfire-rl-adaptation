---
okf_version: "0.2"
---
# Wildfire RL adaptation — baza znanja

## Počni ovdje

- [Završni izvještaj](docs/research/FINAL_REPORT.md) - 2026-12-17: cijeli projekat (RQ-001 budžeti, RQ-002 prioritet, simulator i stvarni požari TRAIN / VALIDATION / TEST 2024), svaki korak s idejom, poster `reports/figures/final-poster.html`.
- [Završni izvještaj (sintetički dio)](docs/research/FINAL_REPORT_SYNTHETIC.md) - TASK-009 (2026-12-13, dopuna 2026-12-15): pitanje, metoda, svi pokušaji, rezultati na testu 1 i T2, prioritetna zona (RQ-002) na T3, grafikoni, poster i ograde.
- [Dnevnik eksperimenata](docs/research/EXPERIMENT_LOG.md) – planovi, uzorci i ishodi za prvi test, T2, T3 i provjere na podacima FEDS-a.
- [Sačuvani izvještaji](reports/synthetic/index.md) – podaci za provjeru rezultata bez ponavljanja eksperimenata.
- [Program završne faze](docs/research/FINAL_PHASE_PLAN.md) – plan od 15. decembra za faze 4–6, završene 17. decembra.
- [Pregled preostalih zadataka od 13. decembra](docs/research/PROJECT_REMAINING_WORK.md) - raniji plan i tadašnje procjene.
- [Plan poslije TASK-051](docs/research/ROADMAP_AFTER_TASK051.md) - faze iz ADR-078 i kriteriji prelaska.
- [Historija istraživanja](docs/research/TASK_051_HISTORY.md) - od TASK-051 do provjera na podacima FEDS, uključujući sastav uzoraka i ograničenja rezultata.
- [TASK-051, plan učenja po budžetu](docs/research/TASK_051_PLAN.md) - ciljevi C1–C3, uzorak i statistički plan prije treninga.
- [TASK-055: izbor platforme `dispatch`](docs/research/PLATFORM_CHOICE.md) - ADR-070: sva mjerenja `timed` naspram `dispatch`; `timed` jači, `dispatch` izabran jer reaguje na budžet i realniji je.
- [TASK-056: CA naspram SimFire-a](docs/research/CA_VS_SIMFIRE_EVIDENCE.md) - postojeći dokazi na 61 TRAIN požaru (ADR-048, arhiva), ograde i plan poštenog mjerenja; preflight podataka.
- [TASK-054: `dispatch` okruženje](docs/research/DISPATCH_CONTROL_ENV.md) - ADR-069/070: `DispatchLineEnv`, izabrana platforma za TASK-051 (PR #28, spojen).
- [TASK-051: checklista za preregistraciju](docs/research/TASK_051_PREREG_CHECKLIST.md) - šta plan mora fiksirati prije koda i ishoda, ista za `timed` i `dispatch`; ne donosi odluke.
- [TASK-053: da li budžet djeluje](docs/research/BUDGET_RESPONSE_CHECK.md) - ADR-067/068: na 36 većih sintetičkih požara `timed` reaguje na budžet (R1 +12,4 pp na drugom seedu).
- [TASK-048 faza B: izbor platforme](docs/research/CA_PHASE_B_COMPARISON.md) - ADR-065: sve tri opcije isprobane na 59 sintetičkih požara; izabran `timed`, usklađivanje vjetra/CRN/rastera obavezno.
- [TASK-048 faza A: paritet CA kontrole](docs/research/CA_CONTROL_PARITY.md) - ADR-063 (predloženo): native CA i bridge su različiti zadaci; urbano, vjetar, izrez, seed i forcing se razlikuju. Opcije su upoređene u fazi B.
- [Šira action-value provjera završena](docs/research/ACTION_VALUE_ROBUSTNESS.md) - TASK-049/ADR-062, tri širenja i LOO61; pozitivan, nestabilan CA prosjek, near/better kriteriji nisu prošli.

- [Završen action-value pokušaj](docs/research/ACTION_VALUE_PILOT.md) - TASK-047/ADR-060, pozitivan CA razvojni prosjek uz široku nesigurnost.

- [Ranija SimFire/CA integracija](docs/research/CA_CORE_INTEGRATION.md) – izdvajanje jezgri i testova.

- [Projekt i pokretanje](README.md) - Cilj istraživanja i minimalni setup.
- [Sažeti projektni kontekst](knowledge/project-context.md) - Najnoviji nalazi, ograničenja i predloženi nastavak.
- [Handoff za kolegu](HANDOFF.md) - Prenosiv nastavak bez chat historije.
- [Trenutno stanje](docs/STATUS.md) - Šta radi, dokazi i ograničenja.
- [Pregled rezultata](docs/NEXT_SESSION.md) - završena ocjena i ranije upute.
- [Prioriteti i prihvat](docs/BACKLOG.md) - rezultati završnih faza i raniji planovi.

## Pronađi detalje i dokaze

- [Kontekst i pravila održavanja](knowledge/index.md) - Mapa koda/zadataka, OKF profil i održavanje.
- [Dokumenti projekta](docs/index.md) - Protokol, zahtjevi, specifikacije, odluke i historija.
- [Podaci](data/index.md) - Porijeklo, FPA-FOD/FEDS kohorta i historijski CFSDS nalazi.
- [Real-case pipeline](docs/research/REAL_CASE_PIPELINE.md) - Jednostavan opis šta stvarni podaci daju (Y), šta simulator prima (X), te jaz početnog fronta.
- [FPA-FOD/FEDS crosswalk i data gate](docs/research/FPA_FEDS_CROSSWALK.md) - Aktivni SimFire benchmark pravac, pokrivenost i stop-uslov.
- [SimFire/FEDS runtime i trening](docs/research/SIMFIRE_ENVIRONMENT.md) - pinovani Python 3.9 runtime, TRAIN-only PPO putanja i no-op gate status.
- [SimFire TRAIN growth gate](reports/real-fire-data/feds-simfire-train-growth-gate-v1.json) - 98 TRAIN požara na ispravljenim ulazima; gate PASS, zamrznut WAF 0.10 / ROS 1.0 (ADR-031); nije fizička validacija.
- [SimFire benchmark i studija budžeta](reports/real-fire-data/feds-simfire-budget-benchmark-adr030-v1.json) - 10 seedova na zamrznutom zapisu; nijedan od šest primarnih testova ne odbacuje, PPO se ne razlikuje od jednostavnih pravila (ADR-032); simulatorski rezultat.
- [SimFire TRAIN no-op screen](reports/real-fire-data/feds-simfire-train-noop-screen-v1.json) - 99 TRAIN požara; rezultat nevažeći zbog gridMET greške (ADR-029), zamijenjen growth gateom.
- [Izvještaji](reports/index.md) - Sintetički pilot, runtime dokazi, FEDS crosswalk i historijski CFSDS replay.
- [Runtime okruženja](docker/index.md) - Pinovani legacy setup i inference bez treniranja.
- [Promjene baze znanja](log.md) - Najnovije promjene prve i veze na detaljnu historiju.

## Ulazi za agente

- [Zajednička pravila](AGENTS.md) - Obavezni kontekst i pravila rada u repozitoriju.
- [Claude ulaz](CLAUDE.md) - Usmjerenje na isti AGENTS i projektni kontekst.
- [Gemini ulaz](GEMINI.md) - Usmjerenje na isti AGENTS i projektni kontekst.
- [GitHub Copilot ulaz](.github/index.md) - Repo instrukcije koje upućuju na zajedničke izvore.
