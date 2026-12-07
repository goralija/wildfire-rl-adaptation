---
type: Playbook
title: Handoff za nastavak projekta
---
# Handoff za nastavak projekta

Stanje **2026-12-07**. Repozitorij je kanonski izvor; Google dokument je sažetak za čitanje.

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
- **Okruženje za učenje (TASK-050)** postoji u dvije alternative, spremne za review:
  `TimedLineEnv` (PR #26, ADR-066) i `DispatchLineEnv` (PR #28, TASK-054, ADR-069).
- **Sljedeće:** tim bira jednu platformu i spaja PR-ove po planu ispod; zatim preregistracija
  TASK-051 (učenje i fine-tuning po budžetu).

Nema dokaza o RL prednosti, fizičkoj validnosti simulatora ni koristi u stvarnom gašenju.
TEST 2024 i VALIDATION ostaju zatvoreni.

**Ova grana je PR #28, alternativa B za TASK-050** ([`DispatchLineEnv`](docs/research/DISPATCH_CONTROL_ENV.md)). Ako je
spojena, PR #26 se zatvara.

## Otvoreni PR-ovi i plan merganja (tim bira `timed` ILI `dispatch`)

`main` = merge PR-a #22 (`f0840e2`). PR-ovi #23–#25 i #29 su zajednička osnova i ulaze u oba
izbora. #26 i #28 su **dvije alternative** za TASK-050 (okruženje za učenje). Obje su
bazirane direktno na #29 i ne zavise jedna od druge, pa se spaja **tačno jedna**.

```
main ← #23 ← #24 ← #25 ← #29 (TASK-053: dokaz za izbor)
                              ├─ #26  TimedLineEnv     (izbor A: timed)
                              └─ #28  DispatchLineEnv  (izbor B: dispatch)
```

| PR | Grana | Sadržaj | ADR |
|---|---|---|---|
| #23 | `codex/action-value-pilot` | action-value pilot i robusnost (TASK-047/049) | 059–062 |
| #24 | `f/task-048-ca-parity-spec` | paritet native CA i bridgea (TASK-048 A) | 063 |
| #25 | `f/task-048-phase-b-comparison` | tri modela linije, pravilo bira `timed` (TASK-048 B) | 064–065 |
| #29 | `f/task-053-budget-response` | provjera budžeta: `timed` po pravilu, `dispatch` opisno (TASK-053) | 067–068 |
| #26 | `f/task-050-timed-env` | alternativa A: `TimedLineEnv` (TASK-050) | 066 |
| #28 | `f/task-054-dispatch-env` | alternativa B: `DispatchLineEnv` (TASK-054) | 069 |

**Šta spojiti, a šta zatvoriti:**

| Odluka tima | Spojiti, ovim redom | Zatvoriti |
|---|---|---|
| A. platforma `timed` | #23 → #24 → #25 → #29 → **#26** | #28 |
| B. platforma `dispatch` | #23 → #24 → #25 → #29 → **#28** | #26 |

Izbor B mijenja platformu koju je izabrao ADR-065. Zato prije TASK-051 treba novi ADR koji
zapisuje odluku tima i razlog (npr. realističnija ekipa, +6,6 pp opisno u TASK-053). Izbor A
samo potvrđuje ADR-065/068. U oba slučaja ostaje rupa u numeraciji ADR-ova (066 ili 069 neće
biti na `main`-u); zatvoreni PR i arhivska grana ostaju trag.

**Čime se odlučuje.** `timed` daje oko dvostruko jači budžetski signal (R1 +12,4 naspram
+6,6 pp) i oko 3× je brži, pa je jeftiniji za učenje. `dispatch` je realističniji model
intervencije (putovanje, povlačenje, sigurnost u `info`), ali s manjim prostorom za učenje.
Oba okruženja imaju isti oblik akcija, budžeta, opažanja i nagrade.

**Historija grana (2026-12-06).** Ranija verzija je imala #28 na #26, pa bi izbor `dispatch`
povukao i `timed` u `main`. Zato je struktura prepravljena: TASK-053 je prebačen direktno na #25,
a TASK-053 je ponovo pokrenut na novim commitovima. Brojke su identične prvom runu; razlikuje
se samo vrijeme. Stare verzije su sačuvane na granama `archive/task-053-first-run`,
`archive/task-050-timed-env-v1` i `archive/task-054-dispatch-env-v1`. Ne spajati ih.
Pri tom prebacivanju je GitHub PR #27 automatski označio kao „merged" u granu
`f/task-050-timed-env` (ne u `main`), jer je ta grana tada sadržavala sve njegove commitove.
Spojen PR se ne može ponovo otvoriti, pa TASK-053 sada nosi **PR #29** s istom granom
`f/task-053-budget-response`. #27 se ignoriše.

**Review 2026-12-07.** PR-ovi #24, #25, #29, #26 i #28 dobili su commitove s ispravkama i
testovima; #23 nije diran, ništa nije spojeno ni zatvoreno, baze PR-ova su iste. Spajanje
ide istim redom kao u tabeli ispod, običnim merge commitom. Ispravke roditelja su u njihovim
fajlovima, a zajednička dokumentacija stanja je samo u listovima #26 i #28, s istim tekstom,
pa redoslijed iz tabele ne daje konflikte (provjereno `git merge-tree` za oba izbora).
Sažetak je u [STATUS](docs/STATUS.md).

**Kako tačno spojiti, da se ne napravi greška:**
1. Spajati **jedan po jedan, odozdo**, kao **„Create a merge commit"**, nikad „Squash" ni
   „Rebase". Squash bi prepisao commitove pa bi se sljedeći PR-ovi sukobili, a hashovi
   preregistracije u izvještajima ne bi postojali u `main`-u.
2. Na repou je `delete_branch_on_merge` isključen, pa GitHub **ne** prebacuje sljedeći PR na
   `main` sam. Nakon svakog mergea, u sljedećem PR-u: **Edit → base: `main`**, sačekati CI, pa
   spojiti. Ako se ovo preskoči, PR se spaja u granu prethodnog PR-a, a ne u `main`.
3. Poslije posljednjeg mergea: `git fetch origin`, provjeriti da `origin/main` sadrži
   `reports/synthetic/budget-response-check-v1.json` i tačno jedan od
   `src/wildfire_rl/timed_control.py` (A) ili `src/wildfire_rl/dispatch_control.py` (B), pa
   zatvoriti nespojeni PR s komentarom koji navodi odluku. Grana zatvorenog PR-a se ne briše.
4. Zatim, u zasebnom malom PR-u, ažurirati trenutne blokove (STATUS, NEXT_SESSION, HANDOFF,
   AGENTS, README, ulazi za agente i BACKLOG): spojeni list opisuje stanje *prije* izbora, s
   obje alternative otvorene. Za izbor B taj PR nosi i novi ADR.

Merge radi Harun. Na Windows klonu treba `git config core.autocrlf false`, jer hash testovi
zamrznutih zapisa inače padaju.

## Šta pročitati, redom

1. [AGENTS](AGENTS.md), [index](index.md), [projektni kontekst](knowledge/project-context.md).
2. [STATUS](docs/STATUS.md), [NEXT_SESSION](docs/NEXT_SESSION.md) i [BACKLOG](docs/BACKLOG.md).
   Najnovije sekcije su na vrhu; starije opisuju stanje na svoj datum. Na primjer, rečenice
   „PR #22 nije mergean" ili „PR #19 čeka merge" više ne važe: oba su spojena.
3. [TASK-053](docs/research/BUDGET_RESPONSE_CHECK.md), [faza B](docs/research/CA_PHASE_B_COMPARISON.md),
   [paritet](docs/research/CA_CONTROL_PARITY.md). Specifikacije okruženja su u PR-ovima #26
   (`TIMED_CONTROL_ENV.md`) i #28 (`DISPATCH_CONTROL_ENV.md`).
4. Najnoviji zapisi u [odlukama](docs/specs/DECISION_RECORDS.md) i
   [experiment logu](docs/research/EXPERIMENT_LOG.md).
5. [Mapa koda](knowledge/code-map.md) za provjere ili implementaciju.

Prije novog koda provjeri `git worktree list`, `git status --short --branch` i stanje PR-ova.
Ranija istraživačka historija (ADR-033–057) je na arhivskoj grani `codex/separate-clip-pilot`
@ `c4062a84`; ne spajati je automatski.

## Pravila koja važe za svakog ko nastavlja

- Agent radi push i otvara PR samo uz Harunov nalog (za faze 1 i 2 dat je dopunom ADR-030, za
  pregled 2026-11-11 u razgovoru), uz nezavisnu reviziju. **Svaki merge radi Harun.**
- TEST 2024 se ne preuzima ni ne otvara. VALIDATION se koristi samo unaprijed registrovano.
- Ne mijenjati gate, kandidate, metrike, statistiku ni pravilo izbora nakon rezultata;
  nova pravila idu u novi ADR prije pokretanja.
- Bez plaćenog ili cloud computea. Dugi poslovi na Harunovom računaru: najviše 4 procesa,
  `nice -n 19`, i unaprijed reći koliko traje (trening ~95 min po seedu; pravilo je u AGENTS.md).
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

**Otvorena timska odluka.** policy-v1 je izjednačen s `direct_flank` (prihvatanje FAIL),
a jasno je bolji od no-op. Treba odlučiti da li se ide dalje (DAgger, duži fine-tune,
oracle osnova za plafon) ili se rad zaključuje sa sadašnjim rezultatom. Za novi pokušaj
predlažemo novu preregistraciju i prihvatanje na novim sjemenima, jer su sjemena 0–255
već korištena za izbor checkpointa (napomena o selekciji u ADR-028). Detalji su u [NEXT_SESSION](docs/NEXT_SESSION.md) i ADR-028.
