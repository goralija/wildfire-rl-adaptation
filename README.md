---
type: Project Overview
title: Wildfire RL adaptation — MPVI
---
# Wildfire RL adaptation — MPVI

Istražujemo može li prilagodba unaprijed treniranog RL agenta **različitim budžetima
intervencija** smanjiti opožarenu površinu u odnosu na početni agent i heuristike,
uz posebno ispitivanje zaštite prioritetnih područja.

## Glavni nalazi

- **Budžet intervencija (H1).** Dodatni trening za određeni budžet nije pokazao pouzdanu
  korist. U zasebnom testu na 187 sintetičkih požara (T2) hibrid A koristi pravilo
  `downwind` za prvu odluku, a naučenog agenta za kasnije odluke. Ni hibrid ni njegova
  dodatno trenirana verzija B nisu dostigli prag za prednost nad pravilom.
- **Prioritetna zona (H2).** Na 187 drugih sintetičkih požara (T3) oba agenta su vidjela
  zonu. Agent P je tokom treninga davao zoni veću težinu od kontrole K. Na oba budžeta
  P je izgubio oko 4 procentna poena (pp) manje zone od K. Pravilo `toward_zone`
  sačuvalo je još oko 12 pp više zone od P.
- **Završna provjera.** Na 19 požara s početnim stanjima iz FEDS-a za 2024. hibrid A je
  na B=2 imao za 0,40 pp veći prosječni spašeni udio od `downwind` (95% interval od −0,11 do
  +0,98 pp). Ispunjen je kriterij neinferiornosti u granici 2 pp. Prednost nije potvrđena.
  Širenje požara i intervencije su simulirani. Simulator nije fizički validiran.

Svih šest faza je završeno. Dostupni su [završni izvještaj](docs/research/FINAL_REPORT.md),
[sintetički rezultati](docs/research/FINAL_REPORT_SYNTHETIC.md),
[poster](reports/figures/final-poster.html) i [historija istraživanja](docs/research/TASK_051_HISTORY.md).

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
   [rubriku](docs/research/REQUIREMENTS_AND_RUBRIC.md), [provjeru simulatora](docs/research/SIMULATOR_AUDIT.md) i [odluke](docs/specs/DECISION_RECORDS.md).
3. Za FPA-FOD/FEDS-CONUS podatke vidi
   [crosswalk](docs/research/FPA_FEDS_CROSSWALK.md) i [SimFire okruženje](docs/research/SIMFIRE_ENVIRONMENT.md).
   Raniji TRAIN no-op screen je poništen (ADR-029); važeći gate je ADR-031, a benchmark
   ADR-032. Ne tretirati PPO smoke kao benchmark. CFSDS/Cell2Fire replayi su
   historijski nalazi opisani u [starom X/Y pipelineu](docs/research/REAL_CASE_PIPELINE.md).

## Pokretanje bez dodatnih biblioteka

Za osnovne testove i mali pilot dovoljan je Python 3.11 ili noviji. Ove komande pokreću
`synthetic-v1` s unaprijed zadanim pravilima. Za pregled rezultata glavnog istraživanja
koristi [dnevnik eksperimenata](docs/research/EXPERIMENT_LOG.md) i [sačuvane izvještaje](reports/synthetic/index.md).

Iz korijena repozitorija pokreni sljedeće komande.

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

## Šta je jedna intervencija

U glavnom istraživanju agent u 0, 12, 24 i 36 h može poslati jednu jedinicu u jedan od osam
sektora ili sačekati. Budžet B označava broj dostupnih jedinica. U završnoj postavci
buldožer putuje do sektora, gradi liniju i po potrebi se povlači. Nakon potrošnje budžeta
ostaje dostupno čekanje, a posljedice se prate do kraja horizonta od 60 h. Detalji su u
[opisu okruženja](docs/research/DISPATCH_CONTROL_ENV.md) i [obračunu štete](src/wildfire_rl/line_damage.py).

U malom pilotu iz gornjih komandi jedna intervencija tretira jednu ćeliju. Tretman ne briše
već nastalu štetu. Za taj model važe [pravila pilota](docs/specs/BUSINESS_RULES.md).

## Ranije provjere

- [Firehose](docs/research/FIREHOSE_VERIFICATION.md) je provjeren u izolovanom
  [Docker okruženju](docker/firehose/README.md). [Opis podataka](docs/research/DATASET.md)
  odnosi se na taj model.
- [SimFire](docs/research/SIMFIRE_ENVIRONMENT.md) koristi zasebno okruženje s Pythonom 3.9.
  Za rezultate nakon ispravke uzorkovanja vremena vidi ADR-031/032 u
  [odlukama](docs/specs/DECISION_RECORDS.md).

## Sadržaj repozitorija

| Putanja | Namjena |
| --- | --- |
| `src/wildfire_rl/` | sintetički engine, baseline politike, evaluacija, optional Gym/RL |
| `tests/` | budžet, šteta, statistika, reproducibilnost, Gym i kratko učenje |
| `configs/` | konfiguracije pilota i zamrznuti planovi eksperimenata u `frozen/` |
| `data/manifests/` | porijeklo, verzije i hash vrijednosti; bez velikih podataka |
| `docs/specs/` | cilj, zahtjevi, arhitektura, pravila i odluke |
| `docs/research/` | literatura, protokol, simulator audit, rubrika |
| `reports/` | sačuvani rezultati, manifesti i grafikoni |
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
