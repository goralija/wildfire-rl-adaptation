---
type: Project Overview
title: Wildfire RL adaptation — MPVI
---
# Wildfire RL adaptation — MPVI

Istražujemo može li prilagodba unaprijed treniranog RL agenta **različitim budžetima
intervencija** smanjiti opožarenu površinu u odnosu na početni agent i heuristike,
uz posebno ispitivanje zaštite prioritetnih područja.

**Stanje (2026-12-17):** svih 6 faza ADR-078 je završeno. Na stvarnim FEDS požarima hibrid A (zaključan, bez treninga na stvarnim podacima) je „nije lošiji“ od `downwind` na TRAIN 2018–19, VALIDATION 2023 i TEST 2024 (ocijenjen jednom; +0,40 pp na B=2, najviše spašeno od svih politika; ADR-083–085). Odgovor na glavno pitanje (RQ-001): budžet djeluje i hibrid ga koristi bolje od pravila, ali poseban trening po budžetu ne pomaže (H1 nije potvrđena); RQ-002: H2 potvrđena. Sve je u [završnom izvještaju](docs/research/FINAL_REPORT.md); [završni poster](reports/figures/final-poster.html) i grafikoni su u `reports/figures/`. Merge PR #36 čeka Haruna.

**Stanje (2026-12-13):** faze 1, 2a i 2b plana su završene (ADR-079/080, TASK-057). Na novom test
skupu T2 (187 sintetičkih požara) hibrid u kojem prvu jedinicu šalje `downwind`, a dalje odlučuje
v3 agent, je +0,89 pp (B=2) i +0,60 pp (B=4) iznad `downwind`. Dotrening B daje +0,64 / +0,19 pp.
Nijedan od 4 preregistrovana testa ne prolazi prag od 1 pp; opisno su oba bolja na 57–63% požara.
Sinteza je gotova: [završni izvještaj](docs/research/FINAL_REPORT_SYNTHETIC.md), grafikoni i poster
u `reports/figures/`. Sljedeća je odluka tima o stvarnim podacima (faza 4). Ranije:

**Stanje (2026-12-12):** plan dalje je u [ROADMAP_AFTER_TASK051](docs/research/ROADMAP_AFTER_TASK051.md)
(ADR-078), a sljedeće je faza 1. TASK-051 je završen (ADR-077). Na novim požarima PPO agent s
buldožerima dostiže nivo `downwind`, ali ga pouzdano ne nadmašuje (−1,65 pp prosjek, bolji na 31
od 56 požara s razlikom). Fine-tuning po budžetu nije pokazan, a sigurnost je jednaka pravilu
([STATUS](docs/STATUS.md)). Ranije stanje (2026-12-08): aktivni pravac je sintetički CA. Tim je izabrao `dispatch` platformu,
realnu ekipu koja putuje, kopa i povlači se ([izbor](docs/research/PLATFORM_CHOICE.md), ADR-070).
[Provjera budžeta](docs/research/BUDGET_RESPONSE_CHECK.md) pokazuje da na većim požarima budžet
djeluje (ADR-068). Sljedeći je preregistrovan pilot učenja i fine-tuninga po budžetu
([plan TASK-051](docs/research/TASK_051_PLAN.md), zamrznut prije treninga, ADR-072; trening još
nije pokrenut). SimFire put (ADR-031/032) nije dao
pouzdanu RL prednost. Simulatori nisu fizički validirani; TEST 2024 i novi VALIDATION ostaju
zatvoreni. Stanje PR-ova: [HANDOFF](HANDOFF.md).

Tim: Amar Hodžić, Belmin Durmo, Harun Goralija. Predmet MPVI.

## Nastavak za pet minuta

Lokalni raspored je **glavni klon → `.worktrees/` → task checkout**, uz ignorisani
`.local/` za radne CSV-ove/grafove/backupe. [Workspace runbook](knowledge/workspace-layout.md)
opisuje rad i trenutni main/PR odnos.

Repo je samostalan **OKF 0.2 knowledge bundle**. [Glavni index.md](index.md) je ulaz
za ljude i agente; [kratki kontekst](knowledge/project-context.md) razlikuje dokaze,
prijedloge i otvorene odluke. [Pravila održavanja](knowledge/maintenance.md) i
[format/provjera](knowledge/okf-format.md) čuvaju isti kontekst kroz naredne sesije.

1. Za novi računar/kolegu počni od [HANDOFF](HANDOFF.md); zatim pročitaj
   [trenutno stanje](docs/STATUS.md) i [upute za narednu sesiju](docs/NEXT_SESSION.md).
2. Pogledaj [istraživački protokol](docs/research/PROTOCOL.md),
   [provjeru simulatora](docs/research/SIMULATOR_AUDIT.md) i [odluke](docs/specs/DECISION_RECORDS.md).
3. Za FPA-FOD/FEDS-CONUS podatke vidi
   [crosswalk](docs/research/FPA_FEDS_CROSSWALK.md) i [SimFire okruženje](docs/research/SIMFIRE_ENVIRONMENT.md).
   Raniji TRAIN no-op screen je poništen (ADR-029); važeći gate je ADR-031, a benchmark
   ADR-032. Ne tretirati PPO smoke kao benchmark. CFSDS/Cell2Fire replayi su
   historijski nalazi opisani u [starom X/Y pipelineu](docs/research/REAL_CASE_PIPELINE.md).

## Pokretanje bez dodatnih biblioteka

Python >=3.11 za jezgru i CA put; SimFire put traži pinovani Python 3.9
([SIMFIRE_ENVIRONMENT](docs/research/SIMFIRE_ENVIRONMENT.md)). Najnoviji lokalni environment receipt koristi Python 3.12.4/macOS
ARM64; u repozitoriju postoji i raniji Python 3.13 snapshot.
Iz korijena repozitorija:

```sh
python3 -m venv .venv
PYTHONPATH=src .venv/bin/python -m unittest discover -s tests -v
PYTHONPATH=src .venv/bin/python -m wildfire_rl.cli --config configs/smoke.json --out runs/smoke-001
PYTHONPATH=src .venv/bin/python -m wildfire_rl.cli --config configs/pilot.json --out runs/pilot-001
```

Svaki izlazni direktorij mora biti nov. RL testovi se preskaču bez optional extra.
Standardni pilot obuhvata 5 politika × 5 budžeta × 12 seedova = **300 epizoda**.
Izlazi: `episodes.csv`, `summary.csv`, `manifest.json`, `budget_damage.svg`.
Primjer provjerenog izlaza je u [reports/pilot](reports/pilot/README.md).

## Opcionalna moderna RL provjera

```sh
.venv/bin/python -m pip install -e '.[rl]'
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m wildfire_rl.train --steps 1024 --out runs/rl-smoke-001
```

Ovo trenira novi mali MaskablePPO u sintetičkom okruženju na CPU-u.
**Ne učitava Firehose težine, ne implementira glavno istraživanje i ne tvrdi poboljšanje.**
Za tačne verzije i platformu vidi kombinovani GIS+RL lock
`requirements/research-macos-arm64-py312.freeze.txt`, raniji RL-only lock
`requirements/rl-macos-py312.freeze.txt`, `requirements/rl-macos-py313.freeze.txt` i
[`environment setup receipt`](reports/environment-setup/README.md).

Za GIS raster/weather obradu instaliraj dodatni `geo` extra zajedno s RL-om:

```sh
.venv/bin/python -m pip install -e '.[rl,geo]' -r requirements/knowledge.txt
```

To daje `rasterio`, `geopandas`, `pyproj`, `xarray`, `rioxarray`, `netCDF4` i CDS API
klijent u istom modernom `.venv`; GIS paketi nisu potrebni legacy Firehose Dockeru.

## Postojeći model i dataset

[Legacy Firehose runtime nalaz](docs/research/FIREHOSE_VERIFICATION.md): 12 uspješnih kratkih
rollouta, ponovljiv seed, budžetski no-op i nepromijenjene težine. [Docker runbook](docker/firehose/README.md)
čuva build i inference komande. Nije bilo treniranja.

[Dataset data card](docs/research/DATASET.md): postojeća mapa 400 ćelija, terrain/fuel
inputi i 130 weather fajlova; zadani test koristi samo bazni Weather.csv. RL iskustvo
nastaje interakcijom, a train/validation/test scenariji tek trebaju biti zamrznuti.

## Šta se računa kao intervencija

Ovaj legacy/synthetic ugovor tretira jednu gorivu ili aktivno zapaljenu ćeliju: trajno je uklanja iz
širenja; cijena je jedna jedinica budžeta. Nema putovanja ekipa, trajanja gradnje,
probabilističkog neuspjeha ni realističnog utroška vode. No-op je besplatan i uvijek
dostupan. Nakon potrošnje budžeta simulacija nastavlja do gašenja ili horizonta.
Sva ikad zapaljena površina ostaje u šteti, čak i kada se kasnije ugasi.
To nije nova SimFire operativna akcija. Predloženi sektor-front/ekipa/linija ugovor
čeka prolaz data gatea i opisan je u [FEDS crosswalk protokolu](docs/research/FPA_FEDS_CROSSWALK.md).
Legacy detalji: [pravila](docs/specs/BUSINESS_RULES.md).

## Sadržaj repozitorija

| Putanja | Namjena |
| --- | --- |
| `src/wildfire_rl/` | sintetički engine, baseline politike, evaluacija, optional Gym/RL |
| `tests/` | budžet, šteta, statistika, reproducibilnost, Gym i kratko učenje |
| `configs/` | male JSON konfiguracije i predloženi splitovi |
| `data/manifests/` | porijeklo, verzije i hash vrijednosti; bez velikih podataka |
| `docs/specs/` | cilj, zahtjevi, arhitektura, pravila i odluke |
| `docs/research/` | literatura, protokol, simulator audit, rubrika |
| `reports/` | mali provjereni rezultati i plan postera |
| `requirements/` | tačne verzije provjerenog optional environmenta |
| `external/`, `runs/`, `artifacts/` | lokalni ignorisani kod trećih strana, izlazi i modeli |
| `private/` | ignorisani originalni mail i slika rubrike; ne objavljivati |

[Glavni indeks znanja](index.md) povezuje cijeli repo; [docs indeks](docs/index.md)
grupiše istraživanje/specifikacije. Agent ulazi su AGENTS.md, CLAUDE.md, GEMINI.md
i .github/copilot-instructions.md, s istim kanonskim pravilima u AGENTS.md.
Ne stavljati `.venv`, cijeli Firehose, težine, privatnu prepisku, velike rastere ili
neprovjerene rezultate u Git. Ne biramo licencu za tim bez njegove odluke;
Firehose/Cell2Fire imaju vlastite licence, vidi [provenance](data/README.md).

## Pošteno tumačenje

Pozitivan nalaz nije unaprijed obećan. Nulti i negativni rezultati su prihvatljivi uz
ispravan protokol. Prioritetna zaštita postoji već u Firehose radu: doprinos treba
vezati za prilagodbu budžetima i pažljivo mjerenje kompromisa, ne samo novu nagradu.
