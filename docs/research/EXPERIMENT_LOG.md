---
type: Experiment Log
title: Experiment log
---
# Experiment log

## TASK-052 — provjera sa stvarnim početnim stanjima, 16–17. decembra 2026.

Hibrid A je u svim fazama koristio iste modele bez dodatnog treninga. Širenje vatre i
intervencije simulirani su u CA okruženju. Razlike su u procentnim poenima spašenog
udjela za A u odnosu na `downwind` pri B=2.

| Skup i plan | Učitano | Ocijenjeno | Razlika i 95% interval | Ishod |
| --- | ---: | ---: | --- | --- |
| [TRAIN 2018–19](../../configs/frozen/task-052-real-train-v1.json) | 98 | 46 | +0,07 [−0,48; +0,71] | [Razvojna provjera D6 prošla](../../reports/synthetic/task-052-real-train-v1.json) |
| [VALIDATION 2023](../../configs/frozen/task-052-real-validation-v1.json) | 20 | 7 | −0,16 [−0,67; +0,14] | [`not_worse`](../../reports/synthetic/task-052-real-validation-v1.json) |
| [TEST 2024](../../configs/frozen/task-052-real-test-v1.json) | 39 | 19 | +0,40 [−0,11; +0,98] | [`not_worse`](../../reports/synthetic/task-052-real-test-v1.json) |

Od 40 požara u [kohorti za 2024.](../../data/manifests/feds-episode-cohort-test2024-v1.json)
jedan nije stao u mapu. Korištena je karta goriva LF2023 jer prethodi požarima iz 2024.
U ocjenu su ušli požari s barem jednom varijantom u kojoj bez intervencije izgori najmanje
500 novih ćelija. VALIDATION i TEST zadovoljili su kriterij neinferiornosti u granici 2 pp.
Prednost nije potvrđena. Detalji su u [ADR-083–085](../specs/DECISION_RECORDS.md).

## TASK-007 — zaštita prioritetne zone, 15. decembra 2026.

[Plan](../../configs/frozen/task-007-priority-v1.json) poredi P i K uz jednako opažanje zone.
Skup [T3](../../reports/synthetic/task-007-t3-manifest.json) obuhvata 187 sintetičkih požara
(321 slučaj). Smanjenje gubitka zone za P prema K iznosi 4,04 pp na B=2 i 4,00 pp na B=4
(Holm p = 0,0002 za oba testa). [Rezultat](../../reports/synthetic/task-007-priority-v1.json)
podržava H2 za to poređenje. Oba intervala razlike u ukupnom spašenom udjelu uključuju nulu.

## TASK-057 — hibrid A i dotrening B na T2, 2026-12-12/13 (ADR-079, ADR-080)

- **Plan:** ADR-079 i config `task-057-hybrid-v1.json` (`c178fe9e…`), commitani prije gradnje T2.
- **T2:** 187 požara, 328 slučajeva, seedovi 76000–76325, sol `TASK057-test2`; gradnja ~38 min
  ([manifest](../../reports/synthetic/task-057-t2-manifest.json)).
- **2a:** hibrid A i 9 pravila, B=1, 2, 4; 57 poslova, 3,6 h na 3 radnika
  ([izvještaj](../../reports/synthetic/task-057-hybrid-A-v1.json)).
- **2b:** 10 dotreninga (10.112 odluka, K1e, samo odluke od 12 h) i 30 ocjena; 40 poslova, 8,5 h,
  bez nastavka od checkpointa ([izvještaj](../../reports/synthetic/task-057-hybrid-B-v1.json)).
- **Provjera B=1:** A i B identični `downwind` na svih 328 slučajeva.
- **Rezultat:**

  | | Prosjek | 95% CI | Holm p | bolji / lošiji požari |
  |---|---:|---|---:|---:|
  | A, B=2 | +0,89 pp | [−0,09; +1,83] | 0,19 | 108 / 66 |
  | A, B=4 | +0,60 pp | [−0,36; +1,49] | 0,38 | 117 / 66 |
  | B, B=2 | +0,64 pp | [−0,27; +1,46] | 0,38 | 116 / 63 |
  | B, B=4 | +0,19 pp | [−0,73; +1,03] | 0,65 | 106 / 78 |

  Nijedan test ne prolazi. Sigurnost je neinferiorna. B − A: −0,25 / −0,41 pp.
- **Lokalno:** `.local/task-057/run-1/` (T2, poslovi, checkpointi B, logovi treninga, redovi).

## TASK-051 — završna ocjena v3, 11. decembra 2026.

[Plan v3](../../configs/frozen/task-051-budget-learning-v3.json) i
[rezultat](../../reports/synthetic/task-051-budget-learning-v1.json) dokumentuju 56 ocijenjenih
požara od 65 početnih (95 slučajeva). Broj 65 u [ADR-077](../specs/DECISION_RECORDS.md) odnosi se na
uzorak prije filtriranja. Na B=2 razlika v3 prema `downwind` iznosila je −1,65 pp.
Nijedan od šest primarnih testova nije pokazao korist prema zadanim kriterijima (ADR-077).

## TASK-051 — plan zamrznut, trening nije pokrenut, 2026-12-08 (ADR-072)

- **Redoslijed prije ishoda:**
  - testovi prije koda (`tests/test_budget_learning.py`);
  - modul `budget_learning.py` i runner `scripts/run_task051_budget_learning.py`;
  - timing pilot;
  - zamrznut zapis `configs/frozen/task-051-budget-learning-v1.json` (`ef29c0bf…`) i ADR-072.
- **Pilot:** samo vrijeme, seedovi 72990–72992 s posebnim solima, ishodi odbačeni u radnicima.
  Kad 3 radnika rade istovremeno: trening 0,73 s po odluci, ocjena 2,7 s po epizodi, oracle
  442 s po požaru. Procjena je ~35 h na 3 radnika. Prvi pilot (1,58 s po odluci) se
  preklopio s drugim lokalnim poslovima i odbačen je. Lokalno: `.local/task-051/pilot-2/`.
- **Run:** još nije pokrenut; čeka korisnikov znak.

## Review 2026-12-07 — dijagnostika radnog vremena `timed` ekipe i brzina okruženja (opisno)

- **Nije preregistrovan eksperiment** i ne ulazi ni u jedno pravilo odluke. Samo fiksne
  politike na sintetičkim požarima; bez učenja, FEDS, VALIDATION-a i TEST-a 2024.
- **Radno vrijeme (PR #25):** `scripts/diagnose_timed_idle_carryover.py` poredi zamrznuti
  `timed` runner (ušteđene minute se troše kasnije) s varijantom u kojoj se gube, na seedovima
  faze B (70000–70059) i TASK-053 (71000–71059), B ∈ {1, 2, 4}, 9 politika. Kopija runnera je
  na svakoj epizodi provjerena bit za bit protiv zamrznutog.
- **Rezultat:** 59 + 36 požara, 2.565 epizoda, ~33 min na 3 radnika; izvještaj
  `reports/synthetic/timed-idle-carryover-diagnostic-v1.json` u PR #25 (commit `4189a18`).
  Promijenjeno je 16–56 epizoda po budžetu, prosjeci najviše +0,31 pp, pojedine epizode do
  35 pp. Faza B: `downwind` B4−B1 [+0,12; +3,8] → [−0,17; +3,7] pp; s izgubljenim minutama
  pravilo ADR-064 bi zadržalo `instant`. TASK-053: +7,7 → +7,4 pp, oba intervala iznad nule.
- **Brzina okruženja (#26 i #28):**
  3 veća požara TASK-053, B ∈ {1, 2, 4}, nasumične legalne akcije, 27 epizoda po okruženju.
  `timed` 0,57 s po epizodi (0,156 s po odluci), `dispatch` 1,49 s (0,385 s); 100.000 odluka
  ~4,3 odnosno ~10,7 CPU-sati. Detalji su u specifikaciji okruženja svake grane.

## TASK-053 — provjera da li budžet djeluje, 2026-12-06 (ADR-067/068)

- **Plan:** `configs/frozen/budget-response-check-v1.json` (`10e098bc…`), commit `72624c7`,
  zamrznut prije ishoda. Pilot na seedovima 70990–70995 je mjerio samo vrijeme i rast.
- **Run:** `timed`, seedovi 71000–71059, 3 radnika, ~18 min. 24 seeda su isključena (rast < 500
  ćelija), ostalo je 36 slučajeva i 3.608 epizoda. Lokalno: `.local/budget-response/run-2/`;
  identičan prvom runu na `eb993d2` (arhiva `archive/task-053-first-run`), osim vremena.
- **Rezultat:** R1 cross-seed B4−B1 = +12,4 pp [+5,8; +20,0], medijan +1,0 pp; `timed` reaguje,
  pa `dispatch` nije pokrenut. [Izvještaj](../../reports/synthetic/budget-response-check-v1.json),
  [tumačenje](BUDGET_RESPONSE_CHECK.md).
- **Naknadno, opisno:** `dispatch` na istih 36 slučajeva, 42 min: R1 +6,6 pp [+2,2; +12,2].
  [Izvještaj](../../reports/synthetic/budget-response-descriptive-v1.json). `instant` je na zahtjev
  korisnika izostavljen; 3 započeta slučaja su obrisana bez gledanja.

## TASK-048 faza B — poređenje varijanti kontrole linije, 2026-12-06

- **Redoslijed prije ishoda:** kod i 19 testova (`dc6cdf9`) prije plana; plan, ADR-064 i
  zamrznut zapis (`e6d9e4d`, sha256 `4b387863…`) prije ijednog analiziranog ishoda.
- **Pilot:** samo vrijeme, na seedovima 69990–69992; ~100 s po slučaju.
- **Glavno pokretanje:** stalo na seedu 70033, koji nema požar koji raste. Operativno pravilo
  „isključi i zabilježi“ (`8aaaa76`) je dodano prije analize, pa je pokretanje nastavljeno.
- **Obim:** 59 slučajeva, 6.372 epizode, ~100 CPU-minuta, 3 radnika s nižim prioritetom.
- **Rezultat:** `instant` daje M1 +4,8 pp, `timed` +1,7 pp [0,1; 3,8], `dispatch` +1,2 pp
  [−0,04; 3,0]. Pravilo bira `timed` (ADR-065).
- **Usklađivanje:** potrebno za P-12, P-13 i P-10; nije potrebno za P-11.
- **Granice:** sintetički požari, bez učenja i bez FEDS, VALIDATION ili TEST podataka.

[Plan i rezultat](CA_PHASE_B_COMPARISON.md),
[izvještaj](../../reports/synthetic/ca-phase-b-comparison-v1.json).

## TASK-049 — šira action-value provjera, 2026-11-28

Plan6edb724c/kod e8ac6763 prije ishoda; sedam novih testova prije implementacije.
Pilot8,08s, puni32nova spread slučaja138,93s, max3nice19radnika. Zamrznuti CA
10,76% prema8,70%, ali spread1 samo5,24% prema12,43%. LOO53/61: CA14,15% prema
11,09%, SF2,21% prema7,30%. Svi near/better false; bez best-seed izbora ili
daljeg podešavanja. Audit1386mask-score ishoda/48frozen putanja/122fold modela i
zasebne statistike PASS. 344pinned assertionsOK, ali shutdownhang/SIGTERM143;329modern(3skip)/266core(35skip),15knowledge/CLI/strict uredno PASS. Stari modeli/hashovi ostali isti. [Nalaz](ACTION_VALUE_ROBUSTNESS.md).
Razvojno, ne fizička validacija; nema novih holdouta/PPO-a/budget tvrdnje ili mergea.

## TASK-047 dopuna — action-value pokušaj završen, 2026-11-28

[ADR-059/060 i rezultat](ACTION_VALUE_PILOT.md): plan eb96badb prije koda/ishoda.
Prvi puni pokušaj zaustavljen prije fittinga zbog pogrešne rekonstrukcije front
reference kad je legacy burned kanal prazan. Prvo padajući test, fix dbcddb6d,
61/61 initial parity PASS; operativni fix17ef653f prije prvog fittinga. Metoda,
alpha, oznake i pragovi nisu promijenjeni. Novi output v2 nije koristio v1 zapise.
Puni run od 10:20:50 CET trajao je 253,89 s, najviše tri nice19 radnika + koordinator.
39/45 joint-positive fitting požara, 16 razvojnih, istih14 primarnih. CA 14,74%
prema najjačoj referenci9,49%, SF2,40% prema11,29%. Povoljan CA prosjek (155,4%
referentnog učinka), ali opisni raspon [−10,42;+9,96] pp; oba frozen near/better
kriterija false. Nema nove PPO/budget/physical tvrdnje ili otvaranja holdouta.
1098mask-score ishoda, dva fit-only model refita i32odluke audit PASS;
16fresh SF putanja, svi CA ishodi fresh u v2. 337pinned/322modern(3skip)/259core(35skip),
15knowledge/CLI/strict PASS. Završeno bez daljeg kandidata; PR22 neizmijenjen.
Lokalno `.local/action-value-v2`, sačuvani guard, freeze, modeli, maske i audit.

## EXP-001 — synthetic pilot
Config `configs/pilot.json`; 5 politika × 5 B × 12 seedova = 300 epizoda.
Namjena: provjera pipelinea i budžetskog računovodstva. Nema RL modela i nema tvrdnje
o adaptaciji. Konačni replay, hashes i rezultati se prilažu u reports/pilot/.

## EXP-002 — optional modern RL smoke
Mala 6×6 mreža; CPU, novi MaskablePPO, 1,024 koraka, training seed 7.
Namjena: dokaz da maskirano učenje, save/load i rollout tehnički rade.
To nije Firehose model niti transfer learning; rollout koristi trening distribuciju.
Težine ostaju lokalno u runs/; mali manifest se čuva u reports/rl-smoke/.

EXP-001 preliminary horizon check: horizon=80 left active fires in some policy/B groups
(e.g. B=16 max-L2 2/12 and priority 3/12). Revised horizon=240 for complete-damage
measurement; this is a technical termination correction, not RL hyperparameter tuning.
All earlier local exploratory outputs remain under ignored runs/.

EXP-001 final: horizon=240, 300 epizoda, 0 truncated; dvostruki replay odgovara svim
metrikama osim runtime_seconds. Config SHA256 je u reports/pilot/replay-check.json.
Pri B=16 max-L2 je u ovom pilotu imao 75.09% opožarenog, no-action 98.37%; to je
samo ponašanje heuristika u sintetičkom svijetu, ne rezultat RL istraživanja.
EXP-002 final: 1,024 koraka, save/reload i validni masked rollout završeni na CPU-u;
manifest u reports/rl-smoke/training_manifest.json. Nema held-out tvrdnje.

## EXP-003 — stvarni Firehose/Cell2Fire inference, bez treniranja
12-case batch u Linux ARM64/Python 3.8/SB3 1.5.0. Oba pretrained modela izvršena,
svih 12 C++ returncodeova 0, reproducibilni seedovi, B=8/no-op, isti input hash i
nepromijenjeni policy tensor hashovi. Sažetak: reports/firehose-verification/.
Svi runovi imaju 58 odluka pod osmosatnim weather capom; ne tumačiti done kao containment.
Originalni reset nije učitao warmup; fixed PPO brojač 206 naspram 207 iz historije.
Odvojeni sync-reset slučaj daje 207/207. Runtime PASS, istraživački adapter još pending.
Ovo nije glavni benchmark: jedan ignition/weather/layout, premalo realizacija za ranking.

## TASK-012 — desk review podataka i protokol, 2026-10-30

Pregledane su primarne CFSDS v1 dokumentacija i peer-reviewed 2026 W.I.S.E. procjena
v1.1, zvanični CWFIS fuel-map katalog i Alberta wildfire data portal. Prijedlog je
razdvojiti glavni online Firehose/Cell2Fire RL benchmark od opcionalne historijske
simulator-verifikacije; Dogrib je povezan slučaj, CFSDS dnevni i input-intenzivan.
Dodane su uloge, ulazne kontrole, scenario ID/split ugovor, moderni-vs-legacy
environment plan i uslovni TASK-011 koraci u REAL_FIRE_DATASETS/DATASET/BACKLOG.

Ovo je desk review, ne eksperimentalni run: nema novog downloada, Firehose builda,
simulacije, treninga ili historijskog replaya u ovom koraku. Odluka o datasetu/obimu,
licencama ulaznih fajlova i scenarijima ostaje otvorena za timsko usaglašavanje.

## TASK-012 follow-up — BiH coverage screen, 2026-10-30

Na korisnikov zahtjev da istraživanje uključi lokalno relevantne stvarne požare,
preuzet je FireSpread_MedEU v2 ZIP (2,751,019 bajtova; SHA256 i download URL u
`reports/real-fire-data/medeu-spatial-screen.json`) u ignorisani `data/raw/`. Geopandas
overlay (dataset EPSG:3035 → WGS84) sa Natural Earth Admin 0 1:110m državnom granicom
našao je sedam kandidata koji dodiruju BiH: EFFIS IDs 12321, 13228, 22108, 25244, 25274,
43482, 205938. Ovo je grubi kandidat-screen, ne konačna lokacijska verifikacija.

Najbolji historijski referent po quality/daily coverage je EFFIS 205938: četiri
uzastopna koraka 2022-07-15..18, svi `very high`, završna površina 637.63 ha i prostor
oko 4.14×4.18 km. Najmanji po površini je 43482 (216.87 ha, 3 koraka), ali extent
2.56×1.71 km i jedan korak medium kvaliteta. Oba pokazuju da hektari sami ne kažu da li
fire extent stane u agentovih 2×2 km.

MedEU shapefile sadrži dnevne poligone i LCCS pokrovne udjele, ne DEM, hourly weather ili
Canadian FBP fuel codes; Zenodo v2 ne prikazuje licencu data arhive. Nije napravljeno
simulator case, data conversion, RL trening ili historijski replay. Environment sada ima
GIS stack; ERA5 CDS auth, kompatibilan BiH fuel/spread model, EFFIS location/MedEU license
checks, grid extent i simulator initial-front importer su i dalje potrebni.

### TASK-012 follow-up — EFFIS fuel layer screen, 2026-10-30

Preuzet je EFFIS European Fuel Map 2017 (250 m, EPSG:3035, NFFL/Anderson); SHA256,
source, licenca napomena i GIS overlay na dva lokalna MedEU događaja nalaze se u
`reports/real-fire-data/medeu-spatial-screen.json`. Ovo je data-screen, ne simulator
eksperiment: EFFIS vrijednosti nisu ubačene u Canadian FBP Cell2Fire, nije napravljena
case konverzija, replay niti trening. MedEU licenca/lokacije, fuel model validacija,
weather/DEM i multi-cell front import ostaju otvoreni.

## ENV-001 — moderni i legacy environment, 2026-10-30

Prvo su u izolovanom task worktreeu napravljeni Python 3.12.4/macOS ARM64 `.venv` i
odvojeni Linux ARM64/Python 3.8 Docker image iz tačno pinovanih Firehose/contrib commitova.
Potom je moderni venv reproduciran u korisnikovom `feature/project-bootstrap` checkoutu
iz istog kombinovanog freezea; tamošnji import, testovi, strict validator, CLI i PPO smoke
su ponovo prošli.
Prošlo je 26 app testa, 15 knowledge testa, strict validator, synthetic CLI smoke,
1,024-koračni optional modern PPO smoke i 12 kratkih Firehose inference slučajeva.
Legacy runtime je offline i training steps=0. Environment/image/package hashovi i
tačne ograničene tvrdnje su u `reports/environment-setup/`.

Poređenje input inventara s ranijim sačuvanim JSON-om pokazalo je potpuno isti rezultat:
141 fajl / 159,595 bajtova, 130 weather traceova po osam redova, 400 ćelijskih redova;
399 Data.csv redova ima 20 polja, jedan ima 19. Ignition 381 i 372 su oba goriva,
ali različite ćelije; to nije off-by-one. Adapter problemi ostaju.


## EXP-004 — CFSDS `2018_747` no-action replay diagnostic, 2026-10-30

Selected route: Canada + CFSDS v1.1 + Canadian FBP/Cell2Fire. One pilot day-pair
(15–16 Aug 2018), in the preliminary train partition. 20×20 cells at 100m; 175 scar
cells plus 31 active-front cells imported through `InitialState.csv`. Inputs: CFSDS
90m burn-arrival raster, official Canadian FBP 2014b fuel map (250m), MRDEM 30m
terrain, ERA5-Seamless 24-row weather series. Target day remains separate from agent input.

Six compiled C++ no-action replays, seeds 123–128; interventions=0, training steps=0,
all runs finished successfully with the same input hash. Every run produced the identical
final grid, 66ha predicted area; observed CFSDS target=15.39ha; area-weighted
precision=.2213, recall=.9491, IoU=.2187, predicted/observed area ratio=4.2893. Nineteen
predicted cells touch the crop edge. Model duration varied from 206 to 363 saved minute
intervals, while the final grid stayed unchanged. Suppression status is unknown; daily
target is satellite-interpolated; daily FWI was held constant in hourly rows. This is an
input/model mismatch diagnostic and not physical validation or a counterfactual agent result.
Receipts: `reports/real-fire-data/2018_747-day228-replay.json` and
`reports/real-fire-data/2018_747-seed-sweep.json`; map:
`reports/real-fire-data/2018_747-day228.png`.

Gate: review fuel/terrain/weather alignment and crop-edge truncation; replay multiple
train fires/seeds; only then decide whether to calibrate and lock heldout cases. No RL
training performed.

## EXP-005 — More CFSDS train cases and zero-warmup check, 2026-10-30

Built and replayed two additional 2018 train day-pairs with the same 20×20/100m
converter, Canadian FBP 2014b map, MRDEM terrain, hourly ERA5-Seamless weather,
historical `InitialState.csv`, and no interventions. The C++ run used `steps-before=0` so
the simulator began at the observed prior-day state. `2018_241` predicted 237 ha versus
12.153 ha observed (IoU=.0376; 62 predicted cells touch the crop edge, final affected
grid=400/400). `2018_1770` predicted 73 ha versus 12.151 ha (IoU=.1361; 26 edge cells).
Each currently has one seed. `2018_241` was also run with `steps-before=20`; final metrics
were identical, so that warmup does not explain its overgrowth. The existing `2018_747`
seed-123 no-action run with zero warmup also reproduced 66 ha / IoU=.2187.

An additional geometrically screened train case, `2014_538`, failed the converter's
fuel compatibility gate because a historical state/target cell maps to Water or
Non-fuel on the 2014b map; it was not sent to C++.

Receipts: `reports/real-fire-data/2018_241-case.json`, `2018_241-day227-replay.json`,
`2018_241-day227-replay-warmup20.json`, `2018_241-day227.png`, and equivalent
`2018_1770-*` files; rejection receipt `2014_538-fuel-rejection.json`. These runs
confirm that geometric crop screening is insufficient and that simulator no-action
behavior needs input/model diagnosis before policy training. No RL training performed.

## EXP-006 — FPA-FOD ↔ FEDS-CONUS ↔ FLE crosswalk, 2026-11-03

Read-only indexed HTTP Range audit of the 60-case, test-excluded FPA-FOD manifest
(40 train in 2018/2019; 20 validation in 2023). Match rule fixed before reading endpoint
results: FEDS `t_st` date within -1/+2 days of FPA discovery date, within 3 km of the
FPA reported point, with exactly one candidate; no final area/perimeter or test data
selects a fire ID. FEDS perimeters are expected at 12h cadence.

The exploratory any-time proximity rule returned 17/40 train and 12/20 validation;
that result was superseded because a perimeter could be near the FPA-FOD point long
after `t_st`, which is not a sound initial-state match. The fixed strict rule requires
an in-radius perimeter during the first 24 hours after `t_st`, inclusive. It returns
13/40 train and 7/20 validation, each with ≥2 consecutive 12h states and ≥5 states
within 48h. Both predeclared thresholds (20/8) fail. The train split was rerun with
the strict spatial-time query. Validation was deterministically post-filtered from
the saved candidate summary because Zenodo DNS was unavailable during continuation;
the original candidate report and this limitation are retained. FLE grouped incident
summary exists for 0/40 train and 13/20 validation cases; validation WFIGS IRWIN
matches are 20/20. The FLE service query is incident-level aggregate, not individual
line geometry.

The first combined run hit Zenodo HTTP 429 on opening the validation-year file after
both train years; split-only reports were then combined locally. A later attempt to
freshly re-read the validation file failed at DNS resolution, so the stricter criterion
was applied offline to the saved earliest-in-radius timestamps. The final combined
report labels that derivation and still records the gate as FAIL.
Exact per-case results, archive metadata and limitations: [combined crosswalk report](../../reports/real-fire-data/fpa-feds-fle-crosswalk-v1.json),
[method/data gate](FPA_FEDS_CROSSWALK.md). This is dataset coverage only: no SimFire
port, no-op simulation, physical-validation claim, PPO training or test-split access.


## EXP-007 — locally verified FEDS crosswalk and expanded candidate frame, 2026-11-03

The initial FPA-FOD frame (40 train/20 validation) was re-audited against locally
cached and checksum-verified FEDS-CONUS `lf_perimeter` archives for 2018/2019/2023. With
the unchanged join rule (FEDS start date -1/+2 days from FPA discovery, at least one
perimeter within 3 km during the first 24 hours from `t_st`, unique fire event), it
returns 19/40 train and 7/20 validation. The exact original frame fails both 20/8
minimums. Six additional train matches versus the prior 13/40 remote report were found
in the complete 2019 archive; the old result remains preserved as historical provenance.

To avoid adding only one post-result match, the same annual FPA-FOD screen snapshots
were treated as the candidate frame: all saved qualifying records for 2018/2019 train
(208) and 2023 validation (56), with the same original year split. The screen was
constructed without the FEDS crosswalk; it requires known date/location, MTBS ID, ten
western states, and reported final size >=5,000 acres. Under the same FEDS rule, 99/208
train and 20/56 validation incidents have unique matches and >=2 consecutive 12h states.
A full event timeline scan confirms all 119 have five exact 12h states from the selected
initial observation through +48h. This revised candidate-frame data-coverage gate passes
20/8. Selection on reported size means the resulting sample is conditioned on large
incidents; this is not a representative US fire sample. Neither area nor MTBS enters the
FEDS ID match, simulator observation, reward, or checkpoint choice. No 2024 test ID/data
was fetched or loaded.

Receipts: `reports/real-fire-data/fpa-feds-original-cohort-crosswalk-local-v1.json`,
`reports/real-fire-data/fpa-feds-candidate-frame-crosswalk-v1.json`,
`data/manifests/fpa-feds-candidate-frame-v1.json`, and
`data/manifests/feds-episode-cohort-v1.json`. Implementation: local-checksum-aware
`scripts/audit_feds_fpa_fle_crosswalk.py`, `scripts/fetch_feds_archive.py`, and
`scripts/build_feds_episode_manifest.py`. SimFire 2.0.1 at upstream commit
`04905b19fe8c10dc08d64faddd00303e0561bb66` was kept in the required separate Python
3.9.25 environment; exact macOS ARM64 lock is
`requirements/simfire-macos-arm64-py39.freeze.txt`.

Gate: data coverage passes for the revised frame, but active-front completeness, regional
fuel/terrain coverage, the SimFire train-only no-op comparison, and map-edge QC remain
open. This is not physical validation or an RL result. No training or test access.

## EXP-008 — SimFire environment and FEDS input integration, 2026-11-03

The active-front archive audit now finds an exact-timestamp `lf_fireline` feature for
all 99 train and 20 validation starts. Each line lies within one 375m FEDS pixel of
its perimeter; boundary overlap varies and is not assumed to be exact everywhere.
The complete initial scar/front fits a fixed 256×256 grid at 180m for 119/119 cases.

Created an isolated Python 3.9.25/macOS ARM64 SimFire 2.0.1 environment pinned to
upstream commit `04905b19fe8c10dc08d64faddd00303e0561bb66`; `uv pip check` passes for
85 packages. Official gridMET `th`, `vs`, and `fm100` annual archives for 2018/2019/2023
were checksum-verified; raw values were sampled at all 119 episode locations for four
12h segments each (396 train, 80 validation). Conversion code maps daily temperature,
wind, and 100h moisture fields to SimFire input units; WAF remains deliberately unset.

One Plateau train case has valid LANDFIRE LF2016 FBFM13 fuel and LF2020 elevation
rasters on the fixed 180m grid. A one-hour no-op integration smoke with placeholder
demo weather ended at 27 cumulative cells (87.48ha), with fire still active. It exposed
and fixed SimFire adapter issues (shape type, parsed runtime units, coarse-cell fire
lifetime). The 90-update lifetime is a shared 180m/30m resolution scaling from the
upstream demo setting; it was not fit to this case's future perimeter.

This is runtime/input integration only, not the historical no-op gate, physical
validation, or a scientific result. Bulk train fuel/terrain coverage, hidden historical
weather rollouts against persistence/ellipse, and map-edge checks remain next. No
suppression action, PPO training, or test-split access occurred.

## EXP-009 — bulk TRAIN inputs and one-case no-op response diagnostic, 2026-11-03

Fetched and validated LANDFIRE FBFM13 plus LF2020 elevation GeoTIFFs for all 99/99
TRAIN episodes (198 rasters, plus FEDS start masks) at the fixed 256×256, 180m grids.
Validation rasters remain unrequested until parameters are selected on TRAIN. The
per-case receipt records source product, resampling, grid metadata and raster SHA-256:
`reports/real-fire-data/feds-simfire-input-train-coverage-v1.json`.

Added a one-case 48h no-op runner that updates SimFire wind/moisture every 12h from the
four historical gridMET segments, then loads the five FEDS perimeters only after the
full run and compares each saved checkpoint. It records IoU, precision/recall, burned hectares,
edge contact, elapsed fire status and the candidate wind-adjustment factor. The future
perimeters are not imported into the simulation or policy.

On the TRAIN Plateau case, WAF values 0.20–0.60 yield the same 61.56ha prediction (three
new cells) and IoU 0.64 against 71.28ha observed. At WAF 0.65, predicted area jumps to
1,244ha by +12h; at 0.75 it is 2,262ha, and at 1.0 it is 9,487ha. Factors 0.75 and 1.0
touch the map edge by +36h and +24h. A 5-minute internal timestep with a 90-minute
active-cell lifetime (18 updates) ran the high-spread 48h case in about 40 seconds.
This timestep is a tested runtime candidate, not a locked simulator choice. Full per-candidate inputs/output hashes and
trajectory summaries are in `reports/real-fire-data/feds-simfire-noop-pilot-v1.json`;
raw full trajectories remain ignored under `.local/`.

This exploratory response check is a single event and does not pass or fail the whole
no-op gate. It shows that neither a WAF nor an internal step can be selected from one
incident: calibrate shared settings on the TRAIN cohort, compare against persistence and
a prespecified ellipse, then fetch validation maps and assess the frozen setup. No PPO,
suppression action, validation map, or test split was run/opened.

## EXP-010 — TRAIN-only SimFire MaskablePPO execution smoke, 2026-11-03

At the user's direct request, added a technical from-scratch PPO path rather than leaving
the work at environment setup. `src/wildfire_rl/feds_simfire_env.py` samples only the 99
manifest TRAIN cases and uses four shared 12h decisions through 48h. Its current
prototype has a no-op and eight directional actions that place up to seven `FIRELINE`
cells for one budget unit. No-op is always legal; the episode continues after budget
exhaustion or fire extinction; cumulative burn is retained if SimFire overwrites a cell
with a line. The observation includes current pooled map/fuel state, budget/time, and
only the current forcing segment. The reward is incremental cumulative SimFire burn;
future FEDS outlines are not loaded by the environment and do not enter observation or
reward. This action design and reward are technical prototypes, not field-validated
fireline operations or selected benchmark definitions.

`scripts/train_feds_simfire.py` completed 64 CPU MaskablePPO decisions, saved and loaded
the checkpoint, then completed a four-decision TRAIN rollout on
`fpa-fod-400500346-south`. WAF `.605` and 5-minute updates were explicit provisional
smoke inputs, not selected parameters. The checkpoint and full receipt remain ignored
in `.local/feds-ppo-smoke-waf-0.605-64steps/`; the manifest labels the run as neither a
benchmark nor research result and hashes the inputs/checkpoint. No validation map or
2024 test record was opened. A separate Plateau no-op rerun at `.605` reproduced 19
cumulative cells/61.56ha, IoU .64 vs 71.28ha, no edge touch at four checkpoints; it
still does not calibrate a cohort or pass the persistence/ellipse gate.

A separate real TRAIN action-branch smoke reset Plateau with budget 1, selected a legal
direction, placed a fireline, spent exactly one unit, then completed the remaining
three no-op decisions through the fixed horizon. This verifies placement and budget
plumbing only; it is not evidence the line is operationally realistic or beneficial.

QA: the complete Python 3.9.25 SimFire suite passes 63 tests; the default Python 3.12
suite passes 60 tests with 9 optional-dependency skips. Strict OKF validation passes
69 Markdown files, the main CLI smoke succeeds, `uv pip check` confirms all 85 packages,
and `git diff --check` passes. The original target UV Python binary is stalled, so its
venv entrypoint uses the verified Python 3.9 base from the preserved neighboring
`cfsds-train-qc` worktree while retaining this worktree's installed packages. This
launcher dependency is local and documented; replace it before moving/removing that
worktree.

## EXP-011 — SimFire TRAIN-only no-op/reference screen, 2026-11-03

Completed eight paired shared-WAF screens on all 99 manifest TRAIN cases. Each used
seed 0, the provisional 5-minute SimFire update, four historical 12-hour gridMET
segments, a 48-hour horizon, and four exact FEDS post-hoc target times (396 scored
case-timepoints per candidate). All eight reports completed 99/99 cases with zero
runner failures. FEDS future outlines were loaded only after the no-op episode and were
never provided to SimFire or the policy. Validation rasters and 2024 TEST were not
loaded.

| WAF | Mean IoU | Mean absolute area error (ha) | Edge-contact timepoints | Strict screen |
|---:|---:|---:|---:|---|
| 0 | .4768 | 2,263.1 | 0 | FAIL |
| .0025 | .4769 | 2,265.0 | 0 | FAIL |
| .01 | .4769 | 2,262.1 | 0 | FAIL |
| .025 | .4679 | 2,314.2 | 0 | FAIL |
| .05 | .4386 | 2,483.8 | 0 | FAIL |
| .10 | .3854 | 3,360.1 | 1 | FAIL |
| .20 | .2984 | 7,176.8 | 22 | FAIL |
| .605 | .1425 | 27,624.2 | 157 | FAIL |

Persistence scored mean IoU .5343 and mean area error 2,351.7ha; the predeclared 2:1
ellipse scored .5308 and 2,346.6ha. The rule required complete coverage, no edge contact,
and both better mean IoU and lower mean area error than each reference. No candidate
passed. WAF .01 has the lowest area error but does not approach reference IoU; WAF .605
has edge contacts in 61/99 cases. Thus no WAF/timebase is selected and benchmark PPO
training remains blocked pending diagnosis and a new train-only screen. This result is
not physical validation; FEDS is satellite-derived and gridMET is a coarse proxy.

A WAF .01 sensitivity run with a 1-minute internal step also completed 99/99 cases.
Mean IoU was .4771 (versus .4769 at 5 minutes), with zero edge contacts; this is no
meaningful change relative to the .054 IoU deficit against the references. The 3/10/15-
minute options were not run, so the internal timestep remains unselected.

Aggregate report: `reports/real-fire-data/feds-simfire-train-noop-screen-v1.json`.
Full per-case reports (with checksums listed in that aggregate) remain in ignored
`.local/feds-noop-diagnostics/`. QA after code changes: SimFire Python 3.9.25 suite
65/65 pass; project Python 3.12 suite 62 pass with 9 optional dependency skips; CLI
smoke passes; all 85 venv packages are compatible; strict knowledge validation passes
69 Markdown files and `git diff --check` is clean.

## EXP-012 — rebuild, reproduction and diagnosis of the TRAIN no-op gate, 2026-11-04

Second macOS ARM64 machine, fresh `.local/`: Python 3.9.25 venv from the pinned freeze
(85 packages, `uv pip check` PASS); FEDS 2018/2019/2023 perimeter and fireline archives
(MD5 match); nine gridMET archives (SHA-256 match); 99/99 TRAIN LANDFIRE/mask inputs with
SHA-256 identical to the committed coverage report. The WAF .01 / 5-min / seed 0 cohort
rerun reproduced ADR-022 exactly (IoU .476852, area error 2,262.1ha) in ~42 s on 7
processes. The stratified [diagnosis](../../reports/real-fire-data/feds-simfire-train-noop-diagnosis-v1.json)
puts the whole IoU deficit in fires that barely grow in FEDS. Decision: ADR-023.

## EXP-013 — preregistered spread-threshold grid and frozen VALIDATION scoring, 2026-11-04 (gate FAIL, nije mjerodavno)

ADR-023 grid ROS {0.35,0.5,0.7} × WAF {0.05,0.2,0.4}, lifetime 90 min, 5-min step, seed 0,
99 TRAIN cases each, zero runner errors. Mean IoU / area error (ha) / edge timepoints:

| ROS \ WAF | 0.05 | 0.2 | 0.4 |
|---|---|---|---|
| 0.35 | .5266 / 2,350.5 / 0 | .4807 / 2,482.4 / 1 | .3886 / 3,239.2 / 20 |
| 0.5 | .5176 / 2,346.4 / 0 | .4410 / 2,695.1 / 2 | .3205 / 5,519.6 / 30 |
| 0.7 | .5012 / 2,375.9 / 0 | .3849 / 3,726.5 / 12 | .2644 / 9,816.9 / 50 |

No pass (persistence .5343 / 2,351.7). Frozen by rule: ROS .35 / WAF .05 as
`FAIL_exploratory`; its TRAIN median 48h growth is 0 cells. ADR-024 adds the free-burn
stress record (WAF .01 / ROS 1.0). [VALIDATION once per record](../../reports/real-fire-data/feds-simfire-validation-noop-v1.json),
20 cases / 80 timepoints: gate freeze IoU .5419 / 1,496.6ha (FAIL vs persistence .5432 /
1,501.9ha); stress IoU .5452 / 1,275.3ha, no edge (meets the strict rule on VALIDATION only).
Heuristic benchmark on the gate-freeze setting (VALIDATION): no-op adds 5.8ha on average
and no heuristic changes that by more than 0.3ha — no room for interventions.

## EXP-014 — budget-adaptation study on the free-burn stress scenario, 2026-11-04 (gate FAIL, nije mjerodavno)

ADR-026 protocol, local CPU (macOS ARM64, 7 env processes). Five seeds × (base PPO at
B=2, 8,064 decisions, about 15–25 min; fine-tunes at B=1/2/4, 3,024 decisions, about
6 min each) = 20 checkpoints, all kept in ignored `.local/ppo/adr024/`; SHA-256 values are
in the [summary](../../reports/real-fire-data/feds-simfire-policy-benchmark-v1.json).
VALIDATION benchmark: 24 policies × 20 fires × B∈{0,1,2,4} = 1,920 episodes in 5.1 min on
7 workers, no errors, with the B=0 determinism check passed. Main result in ADR-027 and its seed-level addendum: base PPO
beats no-op at B=2/4 (−16.6/−19.7ha against a 324ha mean; marginal at B=1). Budget
fine-tuning shows no measurable gain over the frozen base or matched control, but ±12–20ha
effects cannot be excluded with five seeds. The downwind heuristic is at least as good. A first pass with
three seeds was run while seeds 14–15 trained; its 1,280 shared episodes match the final
pass exactly and were not used to change the protocol.
A supplementary TRAIN in-sample benchmark (99 fires, 9,504 episodes, 25 min on 7 workers)
shows the same pattern, so the null is not an overfitting artefact.

## EXP-015 — synthetic CA environment and headroom gate, 2026-11-04 (ADR-028)
New numpy CA on 180 m FBFM13 grids, with units bounded by NWCG production rates and a
counterfactual no-op reward on common random numbers. The heuristic headroom gate went
through four environment versions (v1–v4: growth filter, then the escape and close-call
safety model) and passed on v4: direct_flank saved 0.116 against random, CI [0.069, 0.135].
Details: [environment spec](SYNTHETIC_CA_ENV.md), ADR-028 addenda.

## EXP-016 — PPO from scratch (main-1) and plan B (bc-2, ft-1), 2026-11-04/05
- **main-1.** MaskablePPO for 1.5M steps (~4.3h). Its best validation return on seeds
  0–63 was 0.058. On 0–255 it scored 0.047 against direct_flank's 0.088: FAIL. It built
  line too far from the fire.
- **bc-2.** Behaviour cloning of direct_flank on training seeds ≥ 500M, with ~96%
  agreement.
- **ft-1.** PPO fine-tuning from bc-2. The 200k checkpoint was locked as policy-v1.
- **Acceptance on 0–255.** policy-v1 0.091 against direct_flank 0.088, CI of the
  difference [−0.026, +0.032]: a tie, so FAIL. Against no-op +0.101, CI [0.075, 0.129].
Evidence: [reports/synthetic](../../reports/synthetic/index.md).

## EXP-017 — one-time real-case test and calibration gap, 2026-11-05
119 FEDS starts (99 ex-train, 20 ex-validation) with real LANDFIRE and gridMET inputs,
48h, and outcomes simulated by the CA.
- policy-v1 against no-op: saved +0.120, CI [0.089, 0.154], 100 wins and 2 losses.
- Against direct_flank: equal saved area, +0.048 return because of half as many close
  calls.
- Calibration gap at 48h: median sim/obs area 1.60 (ex-train) and 1.24 (ex-val), median
  IoU 0.27 and 0.30.
Simulator-only; not evidence about real suppression.

## EXP-018 — TASK-027 checks and regenerated gridMET forcing, 2026-11-09
Input provenance only, no simulation result.
- The manifest generator keeps one record per FEDS fire. Columbus (fireID 58826, the same
  fire as sugar-pine) is excluded, leaving 98 TRAIN and 20 VALIDATION cases. Manifest
  sha256 `013be9a1…`.
- FEDS `t` is the AM/PM VIIRS overpass label in local solar time (fireatlas v1.4.1). It is
  now mapped as 01:30/13:30 local solar time, converted to UTC by longitude / 15. Read as
  UTC, it would have moved 236 of 472 segment days and 66 pre-start days.
- Regenerated weather, sha256 `7a51aadd…`, built with the fixed sampler:
  - all 118 cases have a pre-start record;
  - each case has its own cell (118 distinct, at most 2.80 km away);
  - against the defective file `7b0aa405…` (3 distinct cells for 119 records), 115 of 118
    cases moved to another cell.
- One TRAIN no-op smoke run (sugar-pine, WAF .05) loads the new file and completes 4
  decisions. It is a load check, not a gate.
Receipt: [weather coverage report](../../reports/real-fire-data/feds-gridmet-weather-coverage-v1.json).

## EXP-019 — TASK-026 stage 1: growth gate on TRAIN, freeze, one VALIDATION score, 2026-11-09 (ADR-031)
First gate run on the corrected inputs. No-op runs only; no training.
- **Inputs.** Weather sha256 `7a51aadd…`, manifest `013be9a1…`, pinned SimFire, 5-min
  step, lifetime 90 min, seed 0, 7 workers. Hashes were checked before and after the runs.
- **Code.** TRAIN runs from commit e988493, the VALIDATION run from de0e42f, clean tree.
- **Runs.** 17 fixed candidates × 98 TRAIN cases, 25 s to 5.6 min per candidate, about
  23 min in total. All 17 completed 98/98 without errors.
- **Selection.** `scripts/select_feds_growth_gate.py` (committed with its tests before the
  runs) applies ADR-030 §3: 8 of 17 pass; WAF 0.10 / ROS 1.0 is selected with growth IoU
  0.0958 on the 82 growing cases against the ellipse's 0.0258, without edge contact.
- **Known limitation.** On the 16 non-growing cases the selected setting adds a mean of
  8,976 ha beyond observed growth by +48h.
- **Freeze.** `configs/frozen/feds-simfire-growth-gate-freeze-v1.json`, sha256 `7639e3a9…`,
  allowlisted in the same commit, before VALIDATION.
- **VALIDATION, once.** 20/20 cases, 18 growing: growth IoU 0.0983 against 0.0278, no edge
  contact. Not used for selection or for the decision to continue. The committed summary is
  written by `scripts/summarize_feds_validation_gate.py` from the one full report.
- **Reading.** The ellipse adds about 23 cells by +48h where growing fires gained a mean of
  1,219, so the reference is a low bar; SimFire grows 1.8× the observed growth on those fires.
- **Local full reports** (ignored): `.local/gate/adr030/waf-<W>-ros-<R>.json` and
  `validation-frozen.json`; their sha256 values are in the two committed summaries.
A simulator screening result, not a physical validation.
Receipts: [TRAIN gate](../../reports/real-fire-data/feds-simfire-train-growth-gate-v1.json),
[VALIDATION](../../reports/real-fire-data/feds-simfire-validation-growth-gate-v1.json).

## EXP-020 — TASK-026 stage 2: SimFire benchmark and budget study, 10 seeds, 2026-11-09/10 (ADR-032)
Rerun of the ADR-026 study on the ADR-031 freeze record with the ADR-030 §4 statistics.
- **Inputs.** Freeze record sha256 `7639e3a9…` (WAF 0.10 / ROS 1.0), weather `7a51aadd…`,
  manifest `013be9a1…`, pinned SimFire, 5-min step, `last_write`, front-edge lines, previous
  12h forcing in the observation. Hashes were checked before each run.
- **Training.** Seeds 11–20: base MaskablePPO at B=2 (8,064 decisions) and fine-tunes at
  B=1, B=2 (control) and B=4 (3,024 each); 40 policies, 171,360 decisions, 870.6 min of wall
  clock on 7 processes (about 40 min per base, 15 min per fine-tune). Seed 11 from commit
  de0e42f, the rest from e82a1ee (same training code).
- **TRAIN benchmark** (e82a1ee): 98 fires × 44 policies × B ∈ {0,1,2,4} = 17,248 episodes, no
  errors, 247 min including paused workers. Best heuristic at B=2: `advancing_front`
  (−194.4 ha against no-op; `downwind` −187.7).
- **Lock** (c014cf1, before VALIDATION; local until the push after the run): best heuristic,
  TRAIN report hash, 40 checkpoint hashes.
- **VALIDATION benchmark, once** (c014cf1, 4 workers): 20 fires, 3,520 episodes, no errors;
  104 min of wall clock including a 74-min pause. No-op adds 3,464 ha per fire on average.
- **Result.** None of the six primary tests rejects after Holm; every two-level interval
  includes zero. Base PPO − random legal line: −5.5 / +13.6 / +40.4 ha at B=1/2/4; base PPO −
  `advancing_front`: −14.9 / −2.1 / −36.8 ha. Fine-tuning shows no measurable gain.
- **Line burns more than no-op.** 48 of 2,379 line episodes (2.0%) in 3 scenarios; base PPO
  12 of 579.
- **Behaviour (descriptive).** Seven of ten base policies open with one fixed sector in every
  VALIDATION episode; the 40 policies show 10 distinct behaviours and three fine-tunes never
  place a line.
- **Local files** (ignored): `.local/ppo/adr030/`, `.local/bench/adr030-train.json` (sha256
  `709050e6…`), `.local/bench/adr030-validation.json` (`e8068e6b…`).
A simulator benchmark, not evidence about real suppression.
Receipts: [analysis](../../reports/real-fire-data/feds-simfire-budget-benchmark-adr030-v1.json),
[run record](../../reports/real-fire-data/feds-simfire-budget-run-record-adr030-v1.json),
[lock](../../reports/real-fire-data/feds-simfire-budget-validation-lock-adr030-v1.json),
[figure](../../reports/real-fire-data/feds-simfire-budget-benchmark-adr030-v1.png).

## EXP-021 — post-stage-2 review: TRAIN-only analyses and one line probe, 2026-11-11 (exploratory)
Descriptive checks for the [review](review-2026-11-11/SUMMARY.md); no training, no decision, no
VALIDATION reuse (its numbers are only quoted from ADR-032), TEST untouched.
- **Code state.** Commit `61f0ebf`. Inputs: TRAIN benchmark `.local/bench/adr030-train.json`
  (`709050e6…`), weather `7a51aadd…` filtered to `split == "train"`, TRAIN gate run
  `waf-0.1-ros-1.json` (`ba7e91aa…`), manifest `013be9a1…`, freeze record `7639e3a9…`.
- **TRAIN analyses** (no simulation): scripts and outputs in
  [analysis/](review-2026-11-11/analysis/README.md); the independent PR #19 review reran the four
  scripts and reproduced their outputs byte for byte.
- **Line probe** (`analysis/probe_lines.py`): SimFire, `advancing_front`, B=4, 98 TRAIN fires,
  seed 0, front-edge lines. 2,179 line cells placed, none burned; peak spread rate at a line cell
  58.5 ft/min against the 980 ft/min threshold. Output was not saved to a file; numbers are in
  [INTERVENTIONS §1.9](review-2026-11-11/INTERVENTIONS.md).


## 2026-11-24 — zatvaranje istraženog B1 bloka i manja integracija

[Sažetak i provenance](../../reports/real-fire-data/ca-core-summary-v1.json): original512
SF6,75%/CA6,36%, centered3,16/7,93%, separateclip5,11/6,36%. Svi su prethodno istraženi
TRAIN development nalazi; nijedan kandidat ne prolazi oba zamrznuta uslova.
TASK046 je završio6×512/18,49min; audit svih3072koraka,384clipupdateova i96storednative
putanja PASS. Ovo nije freshfullrestore96putanja. Nove integracijske provjere:456raw
opažaja ima identičan encoder, jedan TRAINsmoke u oba backend-a iste wholemaske kao
arhiva. Nema novog treniranja ili holdouta. Opširna historija/ADR033–057 ostaje na
research grani c4062a84; ovdje se ne duplira.
