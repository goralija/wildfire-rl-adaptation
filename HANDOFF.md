---
type: Playbook
title: Handoff za nastavak projekta
---
# Handoff za nastavak projekta

Stanje **2026-12-17**: svih 6 faza ADR-078 je završeno. Na stvarnim FEDS požarima hibrid A (zaključan, bez treninga na stvarnim podacima) je „nije lošiji“ od `downwind` na TRAIN 2018–19, VALIDATION 2023 i TEST 2024 (ocijenjen jednom; +0,40 pp na B=2, najviše spašeno od svih politika; ADR-083–085). Odgovor na glavno pitanje (RQ-001): budžet djeluje i hibrid ga koristi bolje od pravila, ali poseban trening po budžetu ne pomaže (H1 nije potvrđena); RQ-002: H2 potvrđena. Izvještaj: [FINAL_REPORT](docs/research/FINAL_REPORT.md); posteri `reports/figures/final-poster.html` i `task057-poster.html` (s PDF-om). Grana `f/task-052-real-fires`, PR #36 (draft); merge samo uz Harunov OK. Nijedan run nije aktivan.

Stanje **2026-12-13**: faze 1, 2a i 2b iz ADR-078 su završene (ADR-079, ADR-080; TASK-057, PR #34
složen na #33). Na test skupu T2 (187 požara) ni hibrid A ni dotrening B ne prolaze preregistrovani
prag (A +0,89 / +0,60 pp, B +0,64 / +0,19 pp na B=2 / B=4), a opisno su bolji od `downwind` na
57–63% požara. Faza 3 je gotova ([izvještaj](docs/research/FINAL_REPORT_SYNTHETIC.md), grafikoni i poster u
`reports/figures/`); sljedeća je odluka tima o fazi 4. Nijedan run nije aktivan;
lokalni podaci su u `.local/task-057/run-1/` (T2, checkpointi B, logovi). T3 (77000+) je netaknut.

Ranije stanje **2026-12-12**: TASK-051 je završen (ADR-077), a plan dalje je ADR-078 i
[ROADMAP_AFTER_TASK051](docs/research/ROADMAP_AFTER_TASK051.md). Sljedeće je faza 1:
preregistracija hibrida A i dotreninga B i novi test skup T2 od 187 požara. Historija je u
[TASK_051_HISTORY](docs/research/TASK_051_HISTORY.md). Nijedan run nije aktivan. PR-ovi
#30 → #31 → #32 → #33 su složeni i otvoreni. Tačke povratka su
tagovi `task051-v3-beats-downwind` i `task051-v2-downwind-level`. Tekst ispod opisuje stanje
2026-12-08 i važi za historiju. Repozitorij je kanonski izvor; Google dokument je sažetak za čitanje.

## Gdje je projekat (jedan pasus)

Pitanje: može li RL agent s budžetom od B ekipa/smjena smanjiti izgorjelu površinu više od
jednostavnih pravila, i pomaže li fine-tuning za zadani B.
- **SimFire na stvarnim počecima** (ADR-031/032 na `main`-u, ADR-033–057 na arhivi): nijedan
  naučeni pristup nije pouzdano bolji od heuristike.
- **Sintetički CA:**
  - action-value selektor je razvojno obećavajući, ali kriteriji nisu prošli (ADR-059–062);
  - zapisane su razlike native CA i bridgea (ADR-063);
  - od tri modela linije pravilo je izabralo `timed`, liniju koju gradi jedna ekipa (ADR-064/065).
- **TASK-053 (ADR-067/068)** je provjerio da na većim požarima budžet zaista djeluje:
  - `timed`: R1 +12,4 pp [+5,8; +20,0];
  - `dispatch`, opisno: +6,6 pp [+2,2; +12,2].
- **Platforma (ADR-070, 2026-12-07):** tim je izabrao `dispatch` ([`DispatchLineEnv`](docs/research/DISPATCH_CONTROL_ENV.md),
  prava ekipa koja putuje, kopa i povlači se). `timed` je mjerno jači, ali je izbor `dispatch`
  jer reaguje na budžet i mnogo je realniji ([sva mjerenja](docs/research/PLATFORM_CHOICE.md)).
- **TASK-051 (ADR-072, 2026-12-08):** [plan](docs/research/TASK_051_PLAN.md) je zamrznut;
  testovi, runner i timing pilot su urađeni. Trening (~35 h na 3 radnika) kreće tek na
  korisnikov znak.

Nema dokaza o RL prednosti, fizičkoj validnosti simulatora ni koristi u stvarnom gašenju.
TEST 2024 i VALIDATION ostaju zatvoreni.

## Stanje PR-ova (2026-12-08)

`main` sadrži PR-ove #22, #23, #24, #25, #29 i #28 (merge commitovi, redom; posljednji je
`13df34a`). Spajanje je izvršeno po ranijem planu, uz Harunovu dozvolu.
- **#26 (`TimedLineEnv`, ADR-066) je otvoren kao rezerva.** Ne spaja se bez nove odluke tima.
  ADR-066 zato nije na `main`-u (rupa u numeraciji).
- **#30** (`f/task-055-dispatch-platform` → `main`): izbor `dispatch` (ADR-070), plan
  TASK-051 (ADR-071), TASK-056. **#31** (draft, `f/task-051-budget-learning` → #30): kod,
  testovi i freeze TASK-051 (ADR-072 i dopuna). PR-ovi su složeni: kad se #30 spoji, prvo
  prebaciti bazu #31 na `main`, pa tek onda brisati granu.
- #27 je ranije automatski označen kao „merged“ u granu `f/task-050-timed-env`; ignoriše se.
- Arhivske grane `archive/task-053-first-run`, `archive/task-050-timed-env-v1` i
  `archive/task-054-dispatch-env-v1` se ne spajaju.

Novi rad ide u novu granu od `main`-a i novi PR. Za merge: „Create a merge commit“, nikad
squash ni rebase (hashovi preregistracija moraju ostati u historiji). Na Windows klonu treba
`git config core.autocrlf false`.

## Šta pročitati, redom

1. [AGENTS](AGENTS.md), [index](index.md), [projektni kontekst](knowledge/project-context.md).
2. [STATUS](docs/STATUS.md), [NEXT_SESSION](docs/NEXT_SESSION.md) i [BACKLOG](docs/BACKLOG.md).
   Najnovije sekcije su na vrhu; starije opisuju stanje na svoj datum. Na primjer, rečenice
   „PR #22 nije mergean" ili „PR #19 čeka merge" više ne važe: oba su spojena.
3. [Izbor platforme](docs/research/PLATFORM_CHOICE.md), [plan TASK-051](docs/research/TASK_051_PLAN.md),
   [`dispatch` okruženje](docs/research/DISPATCH_CONTROL_ENV.md), [TASK-053](docs/research/BUDGET_RESPONSE_CHECK.md),
   [faza B](docs/research/CA_PHASE_B_COMPARISON.md) i [paritet](docs/research/CA_CONTROL_PARITY.md).
   Specifikacija `timed` okruženja je samo u otvorenom PR-u #26 (`TIMED_CONTROL_ENV.md`).
4. Najnoviji zapisi u [odlukama](docs/specs/DECISION_RECORDS.md) i
   [experiment logu](docs/research/EXPERIMENT_LOG.md).
5. [Mapa koda](knowledge/code-map.md) za provjere ili implementaciju.

Prije novog koda provjeri `git worktree list`, `git status --short --branch` i stanje PR-ova.
Ranija istraživačka historija (ADR-033–057) je na arhivskoj grani `codex/separate-clip-pilot`
@ `c4062a84`; ne spajati je automatski.

## Pravila koja važe za svakog ko nastavlja

- Agent radi push i otvara PR samo uz Harunov nalog (za faze 1 i 2 dat je dopunom ADR-030, za
  pregled 2026-11-11 u razgovoru), uz nezavisnu reviziju. **Svaki merge radi Harun** ili onaj kome on to izričito dozvoli
  (2026-12-07: lanac #23–#25, #29 i #28 spojen uz njegovu dozvolu).
- TEST 2024 se ne preuzima ni ne otvara. VALIDATION se koristi samo unaprijed registrovano.
- Ne mijenjati gate, kandidate, metrike, statistiku ni pravilo izbora nakon rezultata;
  nova pravila idu u novi ADR prije pokretanja.
- Bez plaćenog ili cloud computea. Dugi poslovi na Harunovom računaru: najviše 4 procesa,
  `nice -n 19`, i unaprijed reći koliko traje (TASK-051: ~4 h osnova + ~3 h fine-tune i kontrola po seedu; pravilo je u AGENTS.md).
- Ne commitovati `.local/`, težine modela, sirove podatke, venv. Nikad `git clean -fdx`.
- `spread_aggregation` ostaje `"last_write"`; bez starih checkpointa i bez
  `--allow-legacy-checkpoints`.
- Simulatorski rezultat nije dokaz o stvarnom gašenju; gate PASS nije fizička validacija.

## Okruženje i podaci

**Novi računar.** Kod, manifest i ulazi se obnavljaju iz javnih izvora; ništa iz `.local/` nije u
gitu. Rezultati faza 1 i 2 se ne mogu obnoviti bez ponovnog pokretanja (vidi ispod).

1. SimFire okruženje (Python 3.9, pinovano; freeze fajl je za macOS ARM64):
   [SIMFIRE_ENVIRONMENT](docs/research/SIMFIRE_ENVIRONMENT.md), komande `uv venv` i
   `uv pip install -r requirements/simfire-macos-arm64-py39.freeze.txt`.
2. Ulazi: `scripts/build_feds_simfire_inputs.py --fetch-split train`, zatim
   `--fetch-split validation`; `scripts/fetch_gridmet_archives.py --year 2018 2019 2023`;
   `scripts/sample_gridmet_episode_weather.py`. Tačne komande su u SIMFIRE_ENVIRONMENT.
   `--fetch-split` ponovo piše `reports/real-fire-data/feds-simfire-input-{split}-coverage-v1.json`;
   ta izmjena se ne commituje.
3. Ponovno generisan vremenski fajl dobija **novi sha256** (sampler upisuje `created_utc`).
   Zamrznuti zapis faze 1 navodi `7a51aadd…`. Za VALIDATION okruženje i benchmark odbijaju
   fajl čiji se hash ne slaže sa zamrznutim zapisom; na TRAIN-u se hash samo bilježi u
   izvještaj. Za poređenje s fazama 1 i 2 treba kopija tog fajla od Haruna; novi hash traži
   novi ADR prije korištenja VALIDATION-a. Manifest epizoda je u gitu (sha256 `013be9a1…`).
4. Za završnu predaju prati provjere iz [AGENTS](AGENTS.md): puni unittest suite,
   smoke CLI, `python3 scripts/validate_knowledge.py --strict` i `git diff --check`.
   Posljednji TASK-049 legacy suite ispisao je 344 uspješna testa, ali nije uredno
   završio proces; moderne/core i knowledge provjere su završile uredno. Vidi
   [TASK-049 izvještaj](docs/research/ACTION_VALUE_ROBUSTNESS.md).

**Šta postoji samo lokalno, na Harunovom računaru** (lokacije za orijentaciju, nisu preduslov
za rad; za poređenje s fazama 1 i 2 treba kopija od Haruna, inače ~15 h ponovnog treninga i
benchmarka):

- Python: `.worktrees/overnight-steps-5-8/.local/simfire-venv/bin/python`.
- Faza 1, TRAIN gate za izabranu postavku: `waf-0.1-ros-1.json` (`ba7e91aa…`).
- Vremenski fajl `7a51aadd…`: `.local/backups/gridmet/feds-episode-weather-v1-7a51aadd.json`.
- Faza 1, puni gate izvještaji: `.worktrees/task-026-stage-1/.local/gate/adr030/`.
- Faza 2: `.worktrees/task-026-stage-2/.local/ppo/adr030/` (40 modela),
  `.local/bench/adr030-train.json` (`709050e6…`), `.local/bench/adr030-validation.json` (`e8068e6b…`).
- Stari, neispravni vremenski fajl `7b0aa405…` u `.worktrees/overnight-steps-5-8/.local/gridmet/`
  je dokaz greške: ne dirati. Ne dirati ni necommitovane fajlove u tom worktreeu.
- Zaostali worktreeji (`.claude/worktrees/task-021…024`, `.worktrees/task-027-feds-utc-dedup`)
  i stari procesi (vidi [WORK_LOG](docs/WORK_LOG.md)) uklanjaju se samo uz Harunovo „da“.

## Artifact za tim

Pregled za čitaoca koji ne zna projekat, s dijagramima i grafikonima:
https://claude.ai/artifact/EFi7EXKkvehgTt1GYtoi5Q. Privatan je; Harun ga dijeli kroz meni
Share. Prati stanje repozitorija; kad se razilaze, važi repozitorij. Ko ga ažurira prvo ga
pročita preko linka, pa objavi na isti link. Kopija HTML-a je u
[docs/team-overview](docs/team-overview/README.md), za otvaranje bez pristupa linku.

## Historija

Canada + CFSDS/Cell2Fire, Firehose i noćni SimFire koraci 5–8 su raniji pravci; njihovi
brojevi se ne citiraju kao nalazi (ADR-029). Trag je u
[experiment logu](docs/research/EXPERIMENT_LOG.md) i [odlukama](docs/specs/DECISION_RECORDS.md).

### Sintetički CA (ADR-028; brojevi poništeni ADR-029)

Grane `codex/synthetic-ca-training`, `codex/overnight-steps-5-8` (PR #4) i
`codex/fireline-simfire-benchmark` (PR #3) su spojene u `main` kao historija (ADR-029); kod je
od tada ispravljen (PR #11), a brojevi ispod se ne citiraju. Komande su zapis kako je rađeno.

```sh
git clone https://github.com/goralija/wildfire-rl-adaptation.git
cd wildfire-rl-adaptation
```

**Okruženje.** Sav sintetički rad koristi Python 3.9 venv iz
[`requirements/simfire-macos-arm64-py39.freeze.txt`](requirements/simfire-macos-arm64-py39.freeze.txt)
(numpy 1.26.4, torch 2.3.1, gymnasium 1.1.1, sb3/sb3-contrib 2.7.1). Postupak je u
[SIMFIRE_ENVIRONMENT](docs/research/SIMFIRE_ENVIRONMENT.md). Komande ispod pretpostavljaju
`P=".local/simfire-venv/bin/python"` i `PYTHONPATH=src PYTHONWARNINGS=ignore`.

**Šta treba za šta.**

| Posao | Treba stvarne podatke? | Treba težine? |
|---|---|---|
| Testovi, sintetički trening, BC, validacija na sjemenima | ne | ne (osim `--resume`) |
| Jednokratni test na 119 startova (od TASK-027 118), dijagnostika, viewer | da: `.local/feds-simfire-cases` i gridMET | da |

**Težine** (~27 MB svaka) nisu u gitu. Prilozi su draft GitHub releasea
`synthetic-policy-v1`, koji vide samo članovi s pristupom repou. Preuzmi ih u
`.local/synthetic/locked/` i provjeri hash prije učitavanja (zip sadrži pickle):

```sh
mkdir -p .local/synthetic/locked
gh release download synthetic-policy-v1 --repo goralija/wildfire-rl-adaptation --dir .local/synthetic/locked
for m in policy-v1 bc2 main1-best; do shasum -a 256 -c reports/synthetic/$m.sha256; done
```

**Stvarni ulazi.** `.local/feds-simfire-cases` (~46 MB) i gridMET vrijeme obnavljaju se
iz javnih izvora po [SIMFIRE_ENVIRONMENT](docs/research/SIMFIRE_ENVIRONMENT.md):
`build_feds_simfire_inputs.py --fetch-split train`, zatim `--fetch-split validation`
(freeze zapis je commitan), plus `sample_gridmet_episode_weather.py`. Test split 2024
se ne preuzima. Fajl s vremenom iz TASK-027 (sha256 `7a51aadd…`, prolaz FEDS `t` u lokalnom
sunčevom vremenu) je u `.local/gridmet/` worktreea `task-027-feds-utc-dedup`, s kopijom u
`.local/backups/gridmet/` glavnog klona; worktree koji pokreće fazu 1 kopira ga u svoj
`.local/gridmet/` i provjerava hash. Svako ponovno generisanje daje novi hash (`created_utc`),
koji se onda mora upisati u izvještaj i freeze zapis.

**Komande** (stvarno korištene; sve izlaze u ignorisani `.local/`):

```sh
$P -m unittest discover -s tests -p "test_synthetic*.py"
# PPO od nule (main-1, ~4.5h na 6 procesa)
$P scripts/train_synthetic_ppo.py --steps 1500000 --eval-every 100000 --eval-seeds 64 --out .local/synthetic/runs/main-1
# Plan B: imitacija direct_flank (bc-2), pa PPO fine-tune (ft-1 -> policy-v1)
$P scripts/bc_warm_start.py --init .local/synthetic/runs/main-1/final_model.zip --teacher direct_flank --rounds 40 --episodes-per-round 42 --epochs 8 --keep-rounds 3 --workers 7 --out .local/synthetic/runs/bc-2/bc_model.zip
$P scripts/train_synthetic_ppo.py --resume .local/synthetic/runs/bc-2/bc_model.zip --steps 600000 --eval-every 100000 --eval-seeds 64 --learning-rate 1e-4 --ent-coef 0.001 --clip-range 0.1 --start-stage B --out .local/synthetic/runs/ft-1
# Prihvatanje na sjemenima 0-255 (pravilo iz ADR-028)
$P scripts/evaluate_synthetic_policies.py --seeds 256 --first-seed 0 --workers 7 --subset-from-seed 64 --policies noop,random,direct_flank,protect_urban,downwind_indirect,ppo=.local/synthetic/locked/policy-v1.zip --out .local/synthetic/acceptance.json
# Jednokratni test zaključanih politika na stvarnim startovima
$P scripts/evaluate_real_cases.py --policy-locked --comparator-heuristic direct_flank --workers 7 --policies noop,random,direct_flank,protect_urban,downwind_indirect,ppo=.local/synthetic/locked/main1-best.zip,ppo=.local/synthetic/locked/bc2.zip,ppo=.local/synthetic/locked/policy-v1.zip --out .local/synthetic/real-cases.json
$P scripts/diagnose_synthetic_calibration_gap.py --all --policy-locked --out .local/synthetic/calibration-gap.json
# Viewer: http://127.0.0.1:8766, politika protiv no-op na jednom stvarnom startu
$P scripts/synthetic_case_viewer.py --port 8766
```

**Odluka iz tog vremena (historija, zamijenjena ADR-070/072).** policy-v1 je izjednačen s `direct_flank` (prihvatanje FAIL),
a jasno je bolji od no-op. Treba odlučiti da li se ide dalje (DAgger, duži fine-tune,
oracle osnova za plafon) ili se rad zaključuje sa sadašnjim rezultatom. Za novi pokušaj
predlažemo novu preregistraciju i prihvatanje na novim sjemenima, jer su sjemena 0–255
već korištena za izbor checkpointa (napomena o selekciji u ADR-028). Detalji su u [NEXT_SESSION](docs/NEXT_SESSION.md) i ADR-028.
