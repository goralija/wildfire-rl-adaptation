# Promjene baze znanja

## 2026-12-25: definicije mjera i trag eksperimenata

[Dnevnik eksperimenata](docs/research/EXPERIMENT_LOG.md) povezuje zamrznute planove s
[rezultatima](reports/synthetic/index.md). Izvještaji pojašnjavaju obračun štete,
gubitak zone i broj [ulaza po modelu](docs/research/DISPATCH_CONTROL_ENV.md).
U indeksima su odvojeni rezultati koje je poništio ADR-029.

## 2026-12-25: ispravke uzoraka, zaključaka i statusa projekta

[Historija](docs/research/TASK_051_HISTORY.md) razlikuje 65 početnih i 56 ocijenjenih požara.
[Sintetički izvještaj](docs/research/FINAL_REPORT_SYNTHETIC.md) prikazuje poređenje P i K na T3,
a [završni izvještaj](docs/research/FINAL_REPORT.md) objašnjava kriterij neinferiornosti na
VALIDATION i TEST skupu. [Status](docs/STATUS.md) bilježi spajanje PR-a #36.

## 2026-12-13: faza 3, sinteza (TASK-009)

Dodani su [završni izvještaj](docs/research/FINAL_REPORT_SYNTHETIC.md), `scripts/plot_task057_synthesis.py`,
6 SVG grafikona, tabela brojeva i poster (HTML, PDF) u `reports/figures/`. Osvježeni su STATUS,
NEXT_SESSION, BACKLOG, ROADMAP, historija, indeksi i ulazni fajlovi.

## 2026-12-13: TASK-057 faze 1, 2a i 2b (ADR-079, ADR-080)

Dodani su `src/wildfire_rl/hybrid.py`, `scripts/run_task057_hybrid.py`, `tests/test_hybrid.py`,
zamrznut zapis `configs/frozen/task-057-hybrid-v1.json`, manifest T2 i izvještaji
`task-057-hybrid-A-v1.json` i `task-057-hybrid-B-v1.json`. `train_chunked` može nastaviti učitani
model. Osvježeni su ADR-079 (dvije dopune), ADR-080, STATUS, NEXT_SESSION, BACKLOG, HANDOFF,
AGENTS, ulazi za agente, README, projektni kontekst, indeks, mapa koda, ROADMAP, historija,
EXPERIMENT_LOG i WORK_LOG.

## 2026-12-08: plan TASK-051 zamrznut (ADR-072)

Dodani su `budget_learning.py`, runner TASK-051 s testovima i zamrznut zapis
`configs/frozen/task-051-budget-learning-v1.json`. Plan je dobio sekciju „Zamrznuto“ (pilot,
računanje, promjene prije ishoda). Osvježeni su ADR-072, EXPERIMENT_LOG, STATUS, NEXT_SESSION,
HANDOFF, BACKLOG, AGENTS, ulazi za agente, indeksi i projektni kontekst. Trening nije pokrenut.

## 2026-12-07: `dispatch` izabran i spojen, plan TASK-051, dokazi CA naspram SimFire-a

PR-ovi #23–#25, #29 i #28 spojeni u `main`; #26 otvoren kao rezerva. Dodani su
[izbor platforme](docs/research/PLATFORM_CHOICE.md) (ADR-070), [plan TASK-051](docs/research/TASK_051_PLAN.md)
(ADR-071, predloženo), [CA naspram SimFire-a](docs/research/CA_VS_SIMFIRE_EVIDENCE.md) (TASK-056)
i `requirements/rl-windows-py311.freeze.txt`. Osvježeni su STATUS, NEXT_SESSION, HANDOFF,
BACKLOG, AGENTS, ulazi za agente, README, projektni kontekst, indeksi, mapa koda i checklista.

## 2026-12-07: review PR-ova #24–#29, obje alternative spremne za trening

Commitovi s ispravkama i testovima na #24, #25, #29, #26 i #28 (#23 nije diran, ništa nije
spojeno). U ovoj grani: opažanje v2, filter `min_noop_new_cells`, testovi spremnosti za
trening, mjerenje brzine, [checklista TASK-051](docs/research/TASK_051_PREREG_CHECKLIST.md),
dopune ADR-065/068 i v2 dopuna ADR-a okruženja. Osvježeni su STATUS, NEXT_SESSION, HANDOFF,
AGENTS, CLAUDE, GEMINI, copilot, README, BACKLOG, indeksi i projektni kontekst. Bez treninga.

## 2026-12-06: TASK-054, `dispatch` okruženje (alternativa B za TASK-050)

Dodani su [specifikacija](docs/research/DISPATCH_CONTROL_ENV.md), ADR-069, modul `dispatch_control.py` i
10 testova. Osvježeni su STATUS, NEXT_SESSION, BACKLOG, indeksi, mapa koda i projektni
kontekst. Treninga nema.

## 2026-12-06: usklađena ulazna dokumentacija i plan merganja

HANDOFF ima jasno stanje i tabelu šta se spaja, a šta zatvara, za izbor `timed` ILI `dispatch`
(PR #23–#26, #28, #29: #26 i #28 su alternative na #29, spaja se jedna). TASK-053 (ranije #29, sada #29) je prebačen direktno na #25 i
TASK-053 je ponovo pokrenut; brojke su identične. AGENTS, CLAUDE, GEMINI, copilot, README i projektni kontekst više ne tvrde staro
stanje (ADR-029 kao aktivno, „PR #22 nije mergean", „PR #19 otvoren"). BACKLOG bilježi da su
TASK-028–030 urađeni na arhivi; dodana je napomena o dvostrukom naslovu ADR-061; NEXT_SESSION
usklađuje „minimum za predaju" s definicijom završetka.

## 2026-12-06: TASK-053, provjera budžeta

Dodani su [plan i rezultat](docs/research/BUDGET_RESPONSE_CHECK.md), ADR-067 (plan prije
ishoda) i ADR-068 (rezultat). Dodani su i zamrznut zapis, modul `budget_response.py`, 15 testova,
runner i [izvještaj](reports/synthetic/budget-response-check-v1.json). Osvježeni su STATUS,
NEXT_SESSION, BACKLOG, EXPERIMENT_LOG, WORK_LOG, indeksi, mapa koda, projektni kontekst, HANDOFF,
AGENTS i CLAUDE ulazi. Bez treninga.

## 2026-12-06: TASK-048 faza B, platforma izabrana

Dodani su [plan i rezultat](docs/research/CA_PHASE_B_COMPARISON.md), ADR-064 (plan prije
ishoda, s operativnom dopunom) i ADR-065 (odluka `timed`). Dodani su i zamrznut zapis,
modul `ca_phase_b.py`, 19 testova, skripta za pokretanje i
[izvještaj](reports/synthetic/ca-phase-b-comparison-v1.json). Osvježeni su STATUS,
NEXT_SESSION (put do završetka), BACKLOG, EXPERIMENT_LOG, indeksi, mapa koda, projektni
kontekst, HANDOFF, AGENTS i CLAUDE ulazi.

## 2026-12-06: TASK-048 faza A, paritet CA kontrole

Dodana je [specifikacija pariteta](docs/research/CA_CONTROL_PARITY.md) native CA i
common-control bridgea: 17 redova razlika (P-01–P-17) s izvorima u kodu, uslovi za fazu B
i tri opcije. Dodan je ADR-063 (predloženo) i 19 karakterizacijskih testova u
`tests/test_ca_control_parity.py`. Osvježeni su STATUS, NEXT_SESSION, BACKLOG, indeksi i
mapa koda. Nema promjene ponašanja, treninga ni otvaranja holdouta.

## 2026-12-01: usklađen handoff nakon TASK-049

Osvježeni su [STATUS](docs/STATUS.md), [NEXT_SESSION](docs/NEXT_SESSION.md),
[BACKLOG](docs/BACKLOG.md), [HANDOFF](HANDOFF.md), projektni kontekst i navigacija.
TASK-049/ADR-062 ostaje posljednji nalaz; TASK-048 je označen kao prijedlog
specifikacije CA native-control/budget parnosti, bez odobrenja za trening ili
promjenu ponašanja. Nema novog ADR-a ili eksperimenta; TASK-049 i njegov audit
već su zabilježeni u EXPERIMENT_LOG. Python 3.12 suite 266/266 uz35skip, smoke
CLI i strict OKF85 fajlova PASS. Povezani Google Doc nije dostupan za izmjenu jer
Google Drive konektor nije omogućen u ovom okruženju.

## 2026-11-28: šira action-value provjera završena

[TASK049/ADR-062](docs/research/ACTION_VALUE_ROBUSTNESS.md): tri širenja zamrznutog
CA modela iLOO61 oba backenda. Pozitivan CA prosjek, ali jedna realizacija znatno
slabija i kriteriji false. Audit1386mask-score/122folda PASS; bez novog kandidata,
realnog holdouta ili mergea. Novi nalaz čuva sve slučajeve u jednom kompaktnom JSON-u.

## 2026-11-28: action-value pokušaj završen

[ADR-059/060 i nalaz](docs/research/ACTION_VALUE_PILOT.md): jedan zaključan pokušaj,
CA14,74% prema najjačoj referenci9,49%, SimFire2,40% prema11,29%. Povoljan CA
razvojni prosjek, ali oba near/better kriterija false. 337pinned, audit1098maski,
CLI/knowledge PASS. Nema aktivnog treninga; PR22 neizmijenjen, realni holdouti zatvoreni.

## 2026-11-24: manja integracija iz maina

[ADR-058/opseg](docs/research/CA_CORE_INTEGRATION.md): zadržana jezgra i testovi, opširna istraživačka historija sačuvana na c4062a84. Encoder456opažaja i native maske identični; nema aktivnog treninga ili promovirane PPO prednosti.

## 2026-11-12: pregled nakon faze 2 i novi HANDOFF

- Pet analiza nakon ADR-032 (literatura, kratke epizode, intervencije, šta je stvarno,
  optimizovane heuristike) je u [docs/research/review-2026-11-11](docs/research/review-2026-11-11/SUMMARY.md),
  sa skriptama i izlazima TRAIN-only analiza. Bez treninga; VALIDATION nije ponovo korišten.
- Glavni nalazi: rezultat ADR-032 je očekivan; 48 h nije ograničenje podataka; linija se u
  SimFire-u računa kao spašena površina (odluka otvorena); predložen TASK-028–033.
- [HANDOFF](HANDOFF.md) je prepisan kao jedini ulaz za nastavak (stanje grana i PR-ova,
  redoslijed čitanja, odluke, pravila, okruženje); STATUS, NEXT_SESSION, BACKLOG, kontekst i
  agent ulazi upućuju na njega. Napomene o zastarjelim opisima dodane su u
  `SIMFIRE_ENVIRONMENT.md` i `SYNTHETIC_CA_ENV.md`.
- EXP-021 bilježi TRAIN-only analize i probni run. Nezavisna revizija PR-a #19 je našla da su
  PR #17 i #18 već bili spojeni; HANDOFF, STATUS i NEXT_SESSION su ispravljeni, PR #19 cilja `main`.

## 2026-11-10: TASK-026 faza 2, benchmark i studija budžeta (ADR-032)

- 10 seedova, 40 PPO politika, TRAIN benchmark (98 požara) za izbor heuristike i jedan
  VALIDATION benchmark (20 požara, 3,520 epizoda) na zamrznutom zapisu WAF 0.10 / ROS 1.0.
- Nijedan od šest primarnih testova ne odbacuje nultu hipotezu nakon Holmove korekcije:
  osnovni PPO se ne razlikuje od nasumične legalne linije ni od `advancing_front`
  ([analiza](reports/real-fire-data/feds-simfire-budget-benchmark-adr030-v1.json),
  [ADR-032](docs/specs/DECISION_RECORDS.md)). Fine-tuning po budžetu ne daje mjerljiv dobitak.
- Linija spali više od no-opa u 48 od 2,379 epizoda s linijom. Sedam od deset osnovnih
  politika uvijek kreće istim smjerom, a tri fine-tune politike nikad ne postave liniju.
- Nezavisna revizija PR-a #18 nije našla blokere; dopune su u ADR-032 (preciznije
  formulacije, rezultat bez najvećeg požara, provjere u skripti za zapis o pokretanju).
- Izbor heuristike i hashovi modela su zaključani commitom prije VALIDATION-a
  ([lock](reports/real-fire-data/feds-simfire-budget-validation-lock-adr030-v1.json)); trening
  i oba benchmarka su sažeti u
  [zapisu o pokretanju](reports/real-fire-data/feds-simfire-budget-run-record-adr030-v1.json),
  koji piše `scripts/summarize_budget_adaptation_run.py`.
- Simulatorski rezultat na free-burning zapisu; nije dokaz o stvarnom gašenju. Faza 3 čeka
  korisnikovu odluku.

## 2026-11-09: TASK-026 faza 1, gate PASS i zamrzavanje (ADR-031)

- Gate po ADR-030 §3 na 98 TRAIN požara: 8 od 17 kandidata prolazi; zamrznut je WAF 0.10 /
  ROS 1.0 (IoU rasta 0.0958 prema 0.0258 za elipsu na 82 rastuća požara, bez dodira s rubom).
  [Sažetak gatea](reports/real-fire-data/feds-simfire-train-growth-gate-v1.json),
  [freeze zapis](configs/frozen/feds-simfire-growth-gate-freeze-v1.json).
- VALIDATION je ocijenjen jednom: 0.0983 prema 0.0278 na 18 rastućih požara
  ([izvještaj](reports/real-fire-data/feds-simfire-validation-growth-gate-v1.json)).
- Granica: oba IoU su ispod 0.10 i simulator prerasta nerastuće požare (oko 9,000 ha po
  požaru na TRAIN-u). PASS nije fizička validacija ([ADR-031](docs/specs/DECISION_RECORDS.md)).
- Pravilo izbora je u `scripts/select_feds_growth_gate.py`, commitovano s testom prije
  pokretanja. Faza 2 se radi na grani `f/task-026-stage-2`.
- Nezavisna revizija PR-a #17 nije našla blokere; dopune su u ADR-031 (koliko je elipsa
  niska letvica, skripta za VALIDATION sažetak, dodatni testovi).

## 2026-11-09: TASK-027 spojen; faze 1 i 2 autonomno

- PR #15 je spojen nakon nezavisne revizije. Korisnik je odobrio da agent sam pokrene fazu 1
  i, ako prođe, fazu 2; merge i faza 3 ostaju njegovi ([dopuna ADR-030](docs/specs/DECISION_RECORDS.md)).
- Prompt za sljedećeg agenta: [HANDOFF_STAGE_1_2](docs/HANDOFF_STAGE_1_2.md).

## 2026-11-09: TASK-027, duplikat i FEDS vremenska zona

- Generator manifesta zadržava jedan zapis po FEDS požaru (najniži `fod_id`); columbus je
  isključen, manifest ima 98 TRAIN i 20 VALIDATION ([crosswalk](docs/research/FPA_FEDS_CROSSWALK.md)).
- FEDS `t` nije UTC: to je AM/PM oznaka VIIRS prolaza po lokalnom sunčevom vremenu, upisana
  kao 00:00/12:00 ([dokazi](docs/research/SIMFIRE_ENVIRONMENT.md)). Korisnik je izabrao
  preračun 01:30/13:30 lokalno → UTC po dužini ([dopuna ADR-030](docs/specs/DECISION_RECORDS.md)).
- Novi gridMET fajl (sha256 `7a51aadd…`) ima `pre_start` i vlastitu ćeliju za svih 118
  slučajeva; hash i poređenje sa starim fajlom su u coverage reportu. Sljedeće: PR, revizija,
  pa nalog za fazu 1.

## 2026-11-09: ispravke TASK-021–024 revidirane i spojene

- Svaki PR je pregledao zaseban recenzent s ograničenim kontekstom; nalazi su popravljeni
  prije merge-a: tačan spisak preskočenih testova u CI-ju, gate po ADR-030 §3, elipsa od
  vodeće ivice fronta, observation bez buduće prognoze (pre-start dan), linija bez
  "štednje", fiksna heuristika i opisni real-case test u CA. Dopune ADR-030 to bilježe.
- Sljedeće: TASK-027 i novi gridMET fajl, pa faza 1 uz nalog ([NEXT_SESSION](docs/NEXT_SESSION.md)).

## 2026-11-09: dopuna ADR-030, ćelije linije i nagrada

- Ćelija linije koju no-op vatra zahvati računa se kao šteta i u nagradi za trening, ne
  samo u evaluaciji (odluka korisnika uz PR #11). [Odluke](docs/specs/DECISION_RECORDS.md).

## 2026-11-09: ADR-030, odluke prije ponovnog pokretanja

- Gate na IoU rasta prema downwind elipsi na požarima koji rastu; vrijeme prethodnog
  segmenta u observationu; linija neovisna o koraku; 10 seedova i poređenje s nasumičnom
  linijom; CA: spašena površina primarno, sigurnost kao uslov; 98 TRAIN (bez duplikata).
- [odluke](docs/specs/DECISION_RECORDS.md), [NEXT_SESSION](docs/NEXT_SESSION.md).

## 2026-11-09: revizija PR-ova #3–#5, gridMET ispravka i ADR-029

- gridMET uzorkovanje je koristilo ćeliju prvog požara u godini za sve ostale (97/99
  TRAIN, 19/20 VALIDATION pogrešno); ispravljeno u PR #3.
- Rezultati ADR-022–028 su nevažeći do ponovnog pokretanja; PR-ovi spojeni kao historija.
- Plan ispravki TASK-021–027: [NEXT_SESSION](docs/NEXT_SESSION.md),
  [odluka](docs/specs/DECISION_RECORDS.md).

## 2026-11-05: sintetički CA trening i jednokratni test (ADR-028)

- Novi CA simulator, okruženje s fizički ograničenim jedinicama i kontrafaktualna nagrada.
- PPO od nule nije prošao; imitacija + PPO je dala policy-v1, izjednačenu s heuristikom
  i jasno bolju od no-op. Na 119 stvarnih startova čuva 12% više od no-op (simulirani
  ishod). Jaz kalibracije: medijan IoU 0.27–0.30 na 48h.
- [STATUS](docs/STATUS.md), [NEXT_SESSION](docs/NEXT_SESSION.md),
  [spec](docs/research/SYNTHETIC_CA_ENV.md), [izvještaji](reports/synthetic/index.md).

## 2026-11-04: koraci 5–8 (noćni samostalni rad)

- Ulazi ponovo izgrađeni i reproducirani (isti hashovi, isti WAF .01 IoU). Dijagnoza
  pada gatea i preregistrovana 3×3 mreža (ADR-023): bez prolaza; gate zamrznut kao
  `FAIL_exploratory` (ADR-024).
- Validation skoriran jednom po zapisu; free-burn stress zapis deklarisan za korake 7–8.
- ADR-025: jedinica budžeta = smjena ekipe od 20 ljudi = linija od 7 ćelija; heuristike i
  upareni benchmark. ADR-026/027: 5 seedova, 20 modela, 1,920 VALIDATION epizoda; osnovni
  PPO pobjeđuje no-op, fine-tuning po budžetu nema mjerljive koristi.
- [STATUS](docs/STATUS.md), [NEXT_SESSION](docs/NEXT_SESSION.md),
  [benchmark](reports/real-fire-data/feds-simfire-policy-benchmark-v1.json),
  [odluke](docs/specs/DECISION_RECORDS.md).

## 2026-11-03: Handoff i agent upute usklađeni s ADR-022

- Ažurirani su AGENTS, Claude/Gemini/Copilot ulazi, project context, HANDOFF, README,
  backlog, code map i data/research ulazi da razlikuju data-coverage PASS od TRAIN
  no-op FAIL.
- Ispravljena je zastarjela uputa da je TASK-012/CFSDS još aktivan i da no-op kohortni
  gate tek slijedi. Stariji eksperimenti i odluke ostaju u historiji.
- Sljedeći korak je dijagnostika i ponovljeni zajednički TRAIN gate; validation rasteri
  i TEST 2024 ostaju zatvoreni do prolaza/odgovarajuće faze.

## 2026-11-03: TRAIN-only SimFire no-op screen — gate FAIL

- Osam WAF kandidata je poređeno na istih 99 TRAIN slučajeva i 396 vremenskih tačaka po kandidatu, uz no-op, persistence i fiksnu 2:1 elipsu.
- WAF .01 sa 1-min internim korakom dao je IoU .4771 (naspram .4769 na 5 min), bez rubnog kontakta; zaključak se nije promijenio.
- Nijedan kandidat nije prošao; persistence IoU=.5343, elipsa=.5308, najbolji SimFire=.4769. WAF .605 ima rubne kontakte u 61/99 slučajeva.
- Nije izabran WAF/timebase. Validation rasteri i 2024 TEST ostaju zatvoreni; benchmark PPO čeka dijagnostiku i prolaz novog TRAIN gatea.
- [Izvještaj](reports/real-fire-data/feds-simfire-train-noop-screen-v1.json), [status](docs/STATUS.md), [ADR-022](docs/specs/DECISION_RECORDS.md), [environment record](docs/research/SIMFIRE_ENVIRONMENT.md).

## 2026-11-03: TRAIN-only FEDS/SimFire PPO putanja

- Na korisnikov direktni zahtjev dodan je Gymnasium env i MaskablePPO CLI za 99 TRAIN
  slučajeva. Epizoda ima 48h/četiri 12h koraka; budžet ne prekida epizodu, no-op je uvijek
  legalan, a kumulativno opožarene ćelije ostaju šteta i kad ih SimFire prepiše linijom.
- Agent ne prima buduće FEDS obode; reward koristi samo dodatni simulator burn. Akcijski
  prostor (no-op + 8 kratkih sektorskih fireline poteza) je prototip, ne operativno
  validiran model gašenja.
- Python 3.9.25 venv package check je vraćen na PASS. Pošto je ciljni UV interpreter
  zaglavljen, `bin/python` poziva isti provjereni 3.9 runtime iz sačuvanog susjednog
  worktreea; lokalne biblioteke ostaju u aktivnom venv-u.
- Završio je 64-step CPU PPO smoke, checkpoint save/reload i završni TRAIN rollout.
  Izlaz ostaje ignorisan pod `.local/feds-ppo-smoke-waf-0.605-64steps`. WAF .605 je samo
  provisionalni smoke ulaz; nije kalibrisan. TRAIN cohort gate je naknadno dovršen i
  pao; vidi novi screening izvještaj. Validation mape i test 2024 nisu otvoreni.
- [ADR-021](docs/specs/DECISION_RECORDS.md), [environment/runbook](docs/research/SIMFIRE_ENVIRONMENT.md),
  [TRAIN env](src/wildfire_rl/feds_simfire_env.py), [CLI](scripts/train_feds_simfire.py)
  i [regresijski testovi](tests/test_feds_simfire_env.py).

## 2026-11-03: lokalni FEDS audit, širi candidate frame i SimFire runtime lock

- Checksum-verifikovane su train/validation FEDS perimetar arhive 2018/2019/2023; 2024
  test nije preuzet. Originalna kohorta lokalno daje 19/40 train i 7/20 validation, i
  dalje ispod 20/8. Širi, unaprijed spremljeni FPA screen frame daje 99/208 i 20/56 te
  119 punih FEDS 48h epizoda. Ova eksplicitna izmjena je u [ADR-018](docs/specs/DECISION_RECORDS.md).
- Dodani su local MD5 audit, checksum-aware, year-limited FEDS downloader i episode
  manifest builder. Crosswalk provjerava kompletan event time series nakon ranog
  3km matcha; 14 ciljanih testova prolazi.
- SimFire 2.0.1 pinovan je na upstream commit; Python 3.9 ARM64 freeze/setup je odvojen
  od projekta Python ≥3.11. [Environment record](docs/research/SIMFIRE_ENVIRONMENT.md).
- Active-front, 180m grid i inputi prolaze za 119 train/validation startova, a svih 99
  train slučajeva imaju checksum-verifikovane LANDFIRE rastere. Jedan 48h historijski
  Plateau no-op pilot otkriva strm WAF prag; parametar nije izabran i no-op gate ostaje
  otvoren. Sljedeće: cohort train kalibracija i persistence/elipsa prije validation.
  To nije fizička validacija; nema PPO treninga ni test pristupa.

## 2026-11-03: SimFire/FEDS podaci i pre-agent gate

- Po korisničkoj odluci novi aktivni pravac je SimFire + FPA-FOD/FEDS-CONUS, uz
  ograničeni FLE/ICS-209 post-hoc kontekst. Stari CFSDS/Cell2Fire izbor ostaje historijski.
- Napravljen je test-excluded manifest od 40 train i 20 validation požara; FEDS tražen
  prostornim HTTP Range upitima, bez preuzimanja 1.2 GB godišnjih fajlova.
- Strogi datum/tačka/3 km crosswalk traži obod u prvih 24h od `t_st`; nalazi 13/40
  train i 7/20 validation sa ≥2 uzastopna 12h FEDS stanja. Prag 20/8 pada u oba splita.
  Eksplorativnih 17/12 slučajeva koristilo je preširok vremenski kriterij i supersedovano je.
- FLE grupisani incidentni sažetak: 0/40 train, 13/20 validation. Test nije učitan.
  SimFire nije portovan, no-op replay/PPO nisu pokrenuti. Validation je deterministički
  postfiltriran iz sačuvanih kandidata; nova Zenodo provjera nije uspjela zbog DNS-a.
- [Detaljna metoda i ograničenja](docs/research/FPA_FEDS_CROSSWALK.md),
  [kombinovani JSON](reports/real-fire-data/fpa-feds-fle-crosswalk-v1.json),
  [ADR-017](docs/specs/DECISION_RECORDS.md), [radni dnevnik](docs/WORK_LOG.md).

## 2026-10-30: CFSDS putanja izabrana i prvi stvarni C++ replay

- Po korisnikovoj uputi odabrana je Canada + CFSDS v1.1 + Canadian FBP/Cell2Fire, jer je to najbolji fit postojećem simulatoru. Stvarni historijski rast ostaje zaseban reality-check; RL iskustvo generiše simulator.
- Preuzeto je 2002–2024 CFSDS u Git-ignorisan raw storage; source size/SHA-256 manifest je u `reports/real-fire-data/cfsds-download-manifest.json`. Geometrijski screen za 2014–2024 zadržava do pet kandidata godišnje, 44 ukupno (20 train, 9 validation, 15 test) po požar-godini. To nije iscrpan niti finalan benchmark.
- TASK-017 `InitialState.csv` adapter importuje ranije izgorjeli scar i više aktivnih ćelija. Fixture i stvarni C++ import prošli su.
- Case builder `scripts/build_cfsds_case.py` pretvara `2018_747` u 20×20/100m Firehose ulaze: FBP 2014b gorivo, MRDEM 30m, satni ERA5-Seamless weather i historical start state. Naredni dan ostaje odvojen u `truth/`, ne u agent inputu.
- Novi real-case Docker image je ponovo prošao 12/12 postojećih Sub20 smoke/inference slučajeva; svi C++ kodovi su 0, a PPO težine nepromijenjene. Receipt: `reports/firehose-verification/real-case-image-regression.json`.
- Šest no-action C++ seedova (123–128, bez treninga/intervencija) dalo je identičnu završnu mapu od 66 ha prema CFSDS cilju 15.39 ha; area-weighted IoU 0.2187; svih 6 predikcija je dodirnulo 19 rubnih ćelija modelskog prozora, dok se trajanje simulacije razlikovalo. [Seed-sweep izvještaj](reports/real-fire-data/2018_747-seed-sweep.json). Suppression status je nepoznat. Ovo je mismatch dijagnostika, ne fizikalna validacija ni dokaz politike.
- Case manifest, replay JSON, mapa i update odluka/statusa/backloga su u reports/data/docs. Dodatno pokrenuto pet seed ponavljanja; ukupno šest runova imaju isti input/final mask, dok je trajanje 206–363 simulator minute. Nema treniranja, remote objave, commit-a ili merge-a u ovom koraku.

## 2026-10-30: još dva CFSDS train replaya i fuel QC nalaz

- Pretvoreni su i pokrenuti `2018_241` i `2018_1770` s istim 20×20/100m setupom, satnim ERA5-Seamless vremenom, MRDEM 30m i `steps-before=0`. Bez akcija simulator daje 237 ha / 12.153 opaženih (IoU .0376; 400/400 ćelija zahvaćeno) i 73 ha / 12.151 ha (IoU .1361). Oba imaju po jedan seed.
- `2018_241` je ponovljen sa 20 minuta početnog simulator zagrijavanja: završni grid i mjere ostali su isti. `2018_747` seed 123 takođe je ponovljen bez zagrijavanja, uz iste 66 ha/.2187 mjere.
- Geometrijski kandidat `2014_538` nije prošao converter: bar jedna historijska scar/front/target ćelija postaje water/nonfuel pod Canadian FBP 2014b; nije pokrenut u C++.
- Ažuriran je plotting CLI da datume i event ID čita iz case manifesta. Sačuvani su novi FireCase manifesti, replay JSON-ovi, warmup poređenje, tri karte i fuel-rejection receipt. Nalaz je da se screening po geometriji mora dopuniti fuel QC, a simulator treba kalibraciju/ulaznu dijagnostiku prije RL treniranja.


## 2026-10-30: lokalni BiH FireSpread_MedEU pregled

- Skinut je FireSpread_MedEU v2 ZIP od 2.75 MB u Git-ignorisan `data/raw/` samo za prostorni screening. Presjek sa Natural Earth državnom granicom otkrio je 7 BiH kandidata: EFFIS IDs 12321, 13228, 22108, 25244, 25274, 43482, 205938. Hashovi, datumi, kvalitet i granice metode su u [spatial-screen izvještaju](reports/real-fire-data/medeu-spatial-screen.json); raw nije u Git-u.
- `205938` ima 4 dnevna koraka vrlo visoke kvalitete, ali extenta 4.14×4.18 km; `43482` je 216.87 ha, ali extent 2.56×1.71 km. Oboje prevazilazi postojeći 2×2 km agentov prozor.
- Skinuta je i EFFIS European Fuel Map 2017 (18.2 MB; 250 m; NFFL/Anderson). Overlap daje kodove 4/5/9 za `205938` i 3/5 za `43482`; ovaj format goriva nije kompatibilan direktno s trenutnim Canadian FBP buildom. Rastera, hashova, licencnih napomena i model ograničenja ima u istom [spatial-screen izvještaju](reports/real-fire-data/medeu-spatial-screen.json).
- Preporuka je uslovna: CFSDS ako zadržimo Canadian FBP/Cell2Fire; MedEU ako želimo BiH historijske slučajeve, uz izbor regionalnog fuel modela, license provjeru, potvrdu event lokacija i grid odluku.
- Ažurirani su [X/Y pipeline](docs/research/REAL_CASE_PIPELINE.md), [dataset pregled](docs/research/REAL_FIRE_DATASETS.md), `DATASET`, HANDOFF, STATUS, backlog, manifests, izvori i environment receipt. Nema simulator conversion/replay, treninga ili potvrđene fizike.

## 2026-10-30: dataset prijedlog i ponovljen environment setup

- Početni cross-dataset pregled i environment setup su zabilježeni; noviji rezultat je BiH prostorni screen opisan iznad. Aktuelna preporuka zavisi od toga da li ostajemo na Canadian FBP ili prelazimo na BiH/regionalni model.
- Dodane su odluke koje ostaju otvorene, CFSDS v1.1 istraživanje, model/scenario split ugovor i TASK-014/015/004c redoslijed.
- [Environment receipt](reports/environment-setup/README.md): Python 3.12.4 moderni venv, 26+15 testova, smokeovi i Linux ARM64 legacy image/inference; bez treninga Firehosea.
- Ponovljeni pinovani Sub20 inventar odgovara hash-manifestu; ignition 381/372 su dvije različite gorive ćelije, a Data.csv ima jedan krnji red. Nema konačnog dataset izbora ili fizikalne validacije.

## 2026-10-28: Workspace raspored

- [Runbook](knowledge/workspace-layout.md) definiše mpvi glavni klon, .worktrees i ignorisani .local prostor, uz očuvanje PR-a i dataset prioriteta.
- [Dokaz preseljenja](reports/workspace-relocation.json) čuva hash/package/test provjere i ponovljeni setup iz novog klona.

## 2026-10-28: OKF 0.2 bundle u repozitoriju

- Dodani typed koncepti, lowercase indeksi, [kontekst](knowledge/project-context.md), [mapa koda](knowledge/code-map.md) i [održavanje](knowledge/maintenance.md).
- Root [index](index.md) i [AGENTS](AGENTS.md) vode do izvora i dokaza bez vanjske baze/chat historije; mali agent ulazi dijele ista pravila.
- [OKF profil](knowledge/okf-format.md) pinova specifikaciju; zaseban checker/CI provjerava strukturu i projektne linkove, bez tvrdnje o naučnoj verifikaciji.
- [Završni receipt](reports/knowledge-validation.json) čuva 63-file provjeru, 15 knowledge testova, clean-clone rezultate i hashove; pregled i regresijske ispravke su u [REVIEW](docs/REVIEW.md).

## 2026-10-28: Dataset refinement ostaje otvoren

- Korisnik je ispravio redoslijed: [TASK-012](docs/BACKLOG.md) je prvi projektni korak, izbor i obim još nisu usaglašeni; ADR-009.
- Handoff i PR usklađeni; postojeći runtime nalazi ostaju važeći.

## 2026-10-28: Bootstrap, runtime i pregled izvora

- Sačuvani [pilot](reports/pilot/README.md), [Firehose dokazi](reports/firehose-verification/README.md) i [Dogrib/CFSDS profili](reports/real-fire-data/README.md).
- Detaljan redoslijed, komande, rulings i pregledi su u [WORK_LOG](docs/WORK_LOG.md) i [REVIEW](docs/REVIEW.md).
