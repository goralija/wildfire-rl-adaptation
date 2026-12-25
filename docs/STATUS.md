---
type: Project Status
title: Trenutno stanje — 2026-12-25
sources:
- resource: /docs/research/TASK_051_PLAN.md
- resource: /configs/frozen/task-051-budget-learning-v1.json
- resource: /docs/research/BUDGET_RESPONSE_CHECK.md
- resource: /reports/synthetic/budget-response-check-v1.json
- resource: /docs/research/CA_PHASE_B_COMPARISON.md
- resource: /reports/synthetic/ca-phase-b-comparison-v1.json
- resource: /docs/research/CA_CONTROL_PARITY.md
- resource: /docs/research/ACTION_VALUE_ROBUSTNESS.md
- resource: /reports/real-fire-data/action-value-robustness-v1.json
- resource: /docs/specs/DECISION_RECORDS.md
---
# Trenutno stanje — 2026-12-25

[PR #36](https://github.com/goralija/wildfire-rl-adaptation/pull/36) spojen je u `main` 18. decembra.
U izvještajima su pojašnjeni broj ocijenjenih požara, poređenje P i K i granica
neinferiornosti. [Dnevnik eksperimenata](research/EXPERIMENT_LOG.md) povezuje planove i
sačuvane rezultate. Zapisi ispod prate ranije faze obrnutim vremenskim redom.

## 2026-12-17 (završno) — završni izvještaj i poster

- [Završni izvještaj](research/FINAL_REPORT.md): cijeli projekat, sintetički dio + stvarni TRAIN / VALIDATION / TEST 2024,
  korak po korak s idejama, poređenje sa SimFire studijom, ograde.
- [Završni poster](../reports/figures/final-poster.html) (A0, i [PDF](../reports/figures/final-poster.pdf)) i 5 novih
  grafikona `reports/figures/task052-fig0,7–10` (`scripts/plot_task052_real_fires.py`).
- Izvještaj i posteri su postavljeni oko **glavnog pitanja iz početnog protokola** (RQ-001: prilagodba budžetima intervencija; RQ-002: prioritetna područja), ne oko „buldožera“. Grafikoni i posteri koriste jednostavne nazive; veza s internim je u tabeli „Pojmovi i nazivi“ u izvještaju.

## 2026-12-17 (kraj) — faza 6 završena (ADR-085): TEST 2024, neinferiornost hibrida A u granici 2 pp

- Od 40 požara iz kohorte 2024. u mapu je stalo 39. Požar Monkey Creek nije u cijelosti stao u mapu.
  Nakon provjere rasta u završnu ocjenu ušlo je 19 požara.
- Hibrid A − `downwind` na B=2: **+0,40 pp** [−0,11; +0,98] → **nije lošiji**; 10 boljih, 4 gora, 5 istih.
  „Bolji" se formalno ne tvrdi (p 0,14). Spašeni udio: A 2,03 %, najbolje pravilo 1,74 %, `downwind` 1,63 %.
- Tehnički ispravno i sigurno. Gorivo LF2023 (pre-event; LF2024 bi curio). Plan ADR-078 je izvršen do kraja.

## 2026-12-17 (večer, kasnije) — kapija ponovljivosti prošla; kohorta TEST 2024 ima 40 požara

- Isti kod na 2023 daje tačno 56 redova okvira i 20 VALIDATION epizoda (dopuna ADR-085).
- 2024: 109 zapisa u FPA-FOD filteru, 40 s jedinstvenim FEDS spojem i pet stanja, 0 duplikata →
  **40 TEST požara**, manifest sha256 `1aa371fb…`. Sljedeće: mapa, LANDFIRE LF2023, gridMET 2024.

## 2026-12-17 (večer) — faza 6: ADR-085 prihvaćen (TEST 2024 jednom), brava i graditelj kohorte gotovi

- Plan zamrznut **prije** ijednog podatka iz 2024: `configs/frozen/task-052-real-test-v1.json`
  (sha256 `843e73ec…`). Odluka ista kao ADR-084 (neinferiornost 2 pp na B=2, pa „bolji" fiksnim
  redoslijedom, test tek od 5 požara). Kohorta 2024 po istim pravilima, bez gornje granice.
- **Gorivo LF2023**: karta prije požara iz 2024; LF2024 se ne koristi jer bi vjerovatno već sadržao
  same požare iz 2024 (curenje informacije). Ovo se navodi u svakom izvještaju o TEST-u.
- Kod: `wildfire_rl.test_gate` otvara `test` samo uz taj config (sha256 zakucan); svaki korak lanca
  bez njega odbija TEST. `scripts/build_test2024_cohort.py`: kapija ponovljivosti na 2023 (mora dati
  tačno 20 VALIDATION epizoda), pa kohorta 2024. 26 + 12 novih testova napisano prije koda.

## 2026-12-17 (kasnije) — faza 5 završena (ADR-084): VALIDATION presuda `not_worse`

- Jedna ocjena na 20 VALIDATION požara (2023); filter prolazi 7 (13 varijanti); ulazi provjereni 20/20.
- Hibrid A − `downwind` na B=2: **−0,16 pp** [−0,67; +0,14], iznad granice −2 pp → **nije lošiji**;
  „bolji" se ne tvrdi. B=1 identitet tačan, 0 nedozvoljenih akcija, sigurnost jednaka.
- Spašeni udio je vrlo mali za sve politike (~0,3–0,5 %). Sljedeće: ADR-085 (TEST 2024), uz odluku.

## 2026-12-17 — faza 5: ADR-084 prihvaćen (VALIDATION jednom), kod i testovi spremni

- Korisnik je izabrao: „nije lošiji od `downwind`" u granici 2 pp (B=2), a „bolji" samo ako to
  opravda drugi test (fiksni redoslijed); test tek od 5 požara, inače samo opis.
- Config `configs/frozen/task-052-real-validation-v1.json` (sha256 `9698725d…`) zamrznut prije
  preuzimanja VALIDATION ulaza; runner čita split iz configa; 39 testova prolazi.
- Sljedeće: korisnik preuzima ulaze ([komande](NEXT_SESSION.md)), pa `prepare` i jedna ocjena.

## 2026-12-16 — faza 4 završena (ADR-083): kapija za VALIDATION prolazi

- Stvarni FEDS TRAIN: 98/98 požara učitano; filter ≥ 500 ćelija prolazi 46 požara (81 varijanta).
- Hibrid A − `downwind` na B=2: **+0,07 pp** [−0,48; +0,71] (16 bolje, 10 gore, 20 isto); B=1 identitet
  tačan na svih 81 varijanti; 0 nedozvoljenih akcija; 0 izgubljenih jedinica; sigurnost jednaka.
- Kapija D6 (tehnički + A ≥ `downwind` + sigurnost) **prolazi**. Spašeni udio je mali za sve politike
  (~2 % na B=2), pa su razlike male; ovo je razvojni rezultat, ne potvrda.
- Sljedeće: ADR-084 (plan za VALIDATION 2023, jednom), uz odluku korisnika.

## 2026-12-15 (večer) — faza 4: ADR-083 prihvaćen, kod i testovi spremni (ništa nije pokrenuto)

- Korisnik je prihvatio D1–D7; ADR-083 je prihvaćen, config `configs/frozen/task-052-real-train-v1.json`
  (sha256 `527968ab…`) zamrznut prije ijedne politike na stvarnom požaru.
- Kod: `real_cases.py` (cijeli raster 256×256, vjetar 0,10, 2 varijante, filter 500, urbana zona 91),
  `scripts/run_task052_real_train.py` (`prepare`, `run`, kapija D6); 26 novih testova prolazi.
- Provjera učitavanja (bez simulacije): 98/98 TRAIN požara na 256×256, 60 h, 0 ćelija izvan mape.
- Sljedeće: korisnik pokreće `prepare` i `run` ([komande](NEXT_SESSION.md)).

## 2026-12-15 (kasnije) — PR #35 spojen; završna faza pripremljena (ništa nije pokrenuto)

- PR #35 (TASK-007, H2 potvrđena) je spojen u `main`; izvještaj i poster vode s postignutim.
- Grana `f/task-052-real-fires`: [program završne faze](research/FINAL_PHASE_PLAN.md) i ADR-083
  (prijedlog) za fazu 4. Provjera učitavanja: 98/98 stvarnih TRAIN požara se učitava (rasteri 256×256 kao trening,
  60 h), urbano gorivo u 60/98. Čeka odluke D1–D7, pa testovi i kod.

## 2026-12-15 — TASK-007 završen (ADR-082): H2 podržana u simulatoru

- **Primarno (T3, 187 požara, Holm preko 2):** agent dotreniran s težinom zone (P) gubi **4,0 pp**
  manje zone od istog agenta bez težine (K) na B=2 [+2,4; +5,9] i B=4 [+2,4; +5,7], Holm p 0,0002.
  H2 je podržana na oba budžeta. Opisno: P bolji na 113 i 124 požara, kod svih 10 seedova; medijan
  ~1 pp.
- **Cijena:** ukupno spašeno P − K je −0,1 i −0,2 pp (intervali oko nule); nema izgubljenih jedinica.
- **Sekundarno:** pravilo `toward_zone` čuva zonu ~12 pp više od P, uz neznačajan pad ukupno
  spašenog (~1,8 pp). RL uči u dobrom smjeru, ali jednostavno pravilo je bolje na tom cilju.
- **Ograde:** sintetička zona (maska vrijednosti), jedna težina, samo simulator. H1 se ne mijenja.
- Izvještaj, poster i plan su dopunjeni; PR #35 čeka merge (Harun). Sljedeće: faza 4 (stvarni TRAIN).

## 2026-12-14 (kasnije) — TASK-007 počinje: plan ADR-081 prihvaćen (parametri korisnika)

- Tim je odlučio: prvo TASK-007 (RQ-002 / H2), pa stvarni podaci (faza 4). Poseban PR, grana
  `f/task-007-priority` iz `main`.
- [ADR-081](specs/DECISION_RECORDS.md) je **prijedlog**: zona kao maska vrijednosti, opažanje
  `dispatch-line-v3p` (92), dotrening iz v3 s nultim novim ulazima, uslovi P (`w = 10`) i K (`w = 1`),
  T3 (187 požara od 77000), 2 primarna testa (B=2, 4), prag 3 pp. Parametre je korisnik izabrao
  2026-12-14, prije koda i podataka.
- Kod (`priority.py`, `run_task007_priority.py`), 21 test i zamrznuti config su gotovi.
- T3 izgrađen: 187 požara, 321 slučaj, zone u svih 8 sektora; TRAIN zone za 376/376 slučajeva.
  Dotrening P i K je završen (20 modela, hashovi provjereni); sljedeća je ocjena na T3 (~3–4 h).

## 2026-12-14 — lanac PR-ova #30 → #34 spojen u `main`; RQ-002 zapisan kao otvoren

- **Merge:** uz Harunovu dozvolu PR-ovi #30 → #31 → #32 → #33 → #34 su spojeni redom, merge
  commitom. PR #26 (TimedLineEnv) ostaje otvoren. Novi rad ide u nove grane iz `main`.
- **Usklađenost s početnim planom:** RQ-001 / H1 je odgovoreno u simulatoru (ADR-077, 079, 080).
  RQ-002 / H2 (prioritetna područja, TASK-007) nije bilo u fazama ADR-078; sada je to zapisano u
  izvještaju, posteru, [planu](research/ROADMAP_AFTER_TASK051.md) i
  [preostalom poslu](research/PROJECT_REMAINING_WORK.md) (PDF u `reports/figures/`).
- **Otvorene odluke tima:** faza 4 (stvarni TRAIN, s razlogom) i TASK-007 (eksperiment na T3 ili
  zapis „nije adresirano“). Nezavisne su; računanje ide jedno po jedno.
- **Rizik:** modeli i uzorci u `.local/` nisu u gitu i backup je na istom disku; preporučena je
  kopija van računara.

## 2026-12-13 (kasnije) — faza 3 završena (TASK-009); čeka se odluka tima o fazi 4

- **[Završni izvještaj](research/FINAL_REPORT_SYNTHETIC.md):** cijela priča ADR-071–080, sa svim
  pokušajima, rezultatima i ogradama.
- **Grafikoni** (`reports/figures/task057-fig1..6*.svg`, brojevi u `task057-synthesis-data.json`,
  skripta `scripts/plot_task057_synthesis.py`): put v1 → hibrid, provjera signala, testovi po
  budžetu, fine-tuning, gubici po požaru i broj pobjeda.
- **Poster:** `reports/figures/task057-poster.html` i `task057-poster.pdf` (A0, položeno).
- **Odluka tima o fazi 4 (stvarni TRAIN požari):** prag ADR-079 nije prođen, pa faza 4 ide samo uz
  izričitu odluku tima s razlogom. Inače se projekat zaključuje sintetičkim nalazom.

## 2026-12-13 — faza 2b završena (ADR-080); sljedeća je faza 3 (sinteza)

- **Primarno:** nijedan od 4 testa ne prolazi prag (Holm preko 4):

  | | Prosjek | 95% CI | Holm p |
  |---|---:|---|---:|
  | A, B=2 | +0,89 pp | [−0,09; +1,83] | 0,19 |
  | A, B=4 | +0,60 pp | [−0,36; +1,49] | 0,38 |
  | B, B=2 | +0,64 pp | [−0,27; +1,46] | 0,38 |
  | B, B=4 | +0,19 pp | [−0,73; +1,03] | 0,65 |

- **Opisno:** sve četiri varijante su bolje od `downwind` na 57–63% od 187 požara, s pozitivnim
  medijanom (+0,4 do +0,7 pp). Sigurnost je neinferiorna, a provjera B=1 prolazi za A i B.
- **Dotrening B ne pomaže:** B − A je −0,25 pp (B=2) i −0,41 pp (B=4). Dobitak na trening
  požarima se ne prenosi.
- **Glavni pomak:** prva odluka prepuštena pravilu: −1,65 pp (ADR-077) → +0,89 pp (A).
- **Sljedeće:** faza 3 (sinteza, TASK-009). Faza 4 (stvarni TRAIN) traži izričitu odluku tima, jer
  prag nije prođen.

## 2026-12-13 — faza 2a završena (dopuna ADR-079); sljedeća je faza 2b

- **Rezultat A (B=2):** hibrid 13,43% naspram `downwind` 12,53%, **+0,89 pp** [−0,09; +1,83],
  p 0,047 (4p 0,19). **Prag nije prođen**, jer je prosjek < 1 pp i donja granica < 0.
- **Rezultat A (B=4):** +0,60 pp [−0,36; +1,49]. Prag nije prođen.
- **Opisno, u korist hibrida:**
  - medijan +0,40 / +0,71 pp;
  - bolji na 108 / 117 požara, a lošiji na 66 (sign test p 0,002 / 0,0002, bez korekcije);
  - svih 10 seedova je iznad `downwind`.
- **Sigurnost:** neinferiorna. Provjera B=1 prolazi (identično `downwind` na svih 328 slučajeva).
- **Poređenje s ADR-077:** sam v3 agent je bio −1,65 pp, a hibrid s istim modelima je +0,89 pp.
- **Sljedeće:** faza 2b (dotrening B, ~8–10 h) iz korisnikovog terminala, plan nepromijenjen.
  Konačni Holm i ADR-080 dolaze poslije nje. Izvještaj:
  [task-057-hybrid-A-v1](../reports/synthetic/task-057-hybrid-A-v1.json).

## 2026-12-12 (veče) — faza 1 završena (ADR-079); sljedeća je faza 2a

- **ADR-079** preregistruje hibrid A (`downwind` u 0 h, zatim v3 agent, bez treninga) i dotrening
  B (isti hibrid, v3 modeli dodatno trenirani samo za odluke od 12 h, na TRAIN požarima)
  zajedno, prije gradnje T2. Config: `configs/frozen/task-057-hybrid-v1.json`.
- **Primarno** (odluka korisnika prije podataka): A i B − `downwind` na B=2 i B=4, Holm preko 4,
  prosjek kao mjera. Medijan, broj pobjeda, udio pobjeda i sign test se uvijek prijavljuju, ali
  ne odlučuju.
- **T2:** 187 požara, 328 slučajeva, seedovi 76000–76325, sol `TASK057-test2`; hashovi su u
  [manifestu](../reports/synthetic/task-057-t2-manifest.json). Nijedna politika nije pokrenuta
  na T2.
- **Kod:** `src/wildfire_rl/hybrid.py`, `scripts/run_task057_hybrid.py`, `tests/test_hybrid.py`.
- **Git:** grana `f/task-057-hybrid`, draft PR #34 složen na #33.
- **Sljedeće:** faza 2a (hibrid A i 9 pravila na T2, ~3,5–4,7 h) iz korisnikovog terminala.

## 2026-12-12 (kasnije) — dogovoren plan dalje (ADR-078); sljedeća je faza 1

- **Historija:** cijeli TASK-051 je zapisan u
  [TASK_051_HISTORY](research/TASK_051_HISTORY.md), pozitivni i negativni rezultati, korišteno i
  nekorišteno, bugovi, prekidi i lekcije.
- **[Analiza gubitaka](research/TASK_051_LOSS_ANALYSIS.md), opisno:**
  - gubitak nose rijetki požari gdje `downwind` pogađa tačno;
  - agent u 75% slučajeva mijenja prvu odluku;
  - na B=4 agent je opisno barem jednako dobar (+0,19 pp, p 0,88);
  - budžet pomaže agentu više nego pravilu (+5,4 naspram +3,9 pp, B4 − B1).
- **[Plan](research/ROADMAP_AFTER_TASK051.md) (ADR-078):**
  - faza 1: preregistracija hibrida A i dotreninga B (ADR-079) i test skup T2 od 187 požara;
  - zatim 2a, 2b, 3 (sinteza), 4 (stvarni TRAIN), 5 (VALIDATION jednom), 6 (TEST 2024 na kraju);
  - svaka faza ima uslov prelaska.
- **Git:** PR #33 (`f/task-057-roadmap`) je složen na #32. Ništa nije zatvoreno ni spojeno.
- Nema aktivnog runa.

## 2026-12-12 — TASK-051 završen: rezultat na novim požarima (ADR-077)

Puni run v3 je završen (164/164 poslova, ~33 h). Od 65 novih požara (73000–73099) njih 56 imalo je
barem jednu varijantu s rastom od najmanje 500 ćelija bez intervencije. Svih šest primarnih testova
obuhvatilo je tih 56 požara ([95 slučajeva](../reports/synthetic/task-051-budget-learning-v1.json)).

| | Agent | `downwind` | Razlika |
|---|---:|---:|---:|
| B=1 | 8,60% | 9,95% | −1,35 pp |
| **B=2 (C1)** | **11,57%** | **13,22%** | **−1,65 pp** [−4,8; +1,2] |
| B=4 | 14,01% | 13,82% | +0,19 pp |

- **C1 nije pokazan.** Agent je bolji na 31 požaru, a lošiji na 25 (medijan +0,37 pp), ali na
  dijelu požara gubi mnogo.
- **C2 nije pokazan.** Fine-tuning za B=1 i B=4 daje +0,1 do +0,95 pp, sve ispod praga.
- **C3 prolazi:** 0 izgubljenih jedinica, bliski susreti +0,03 do +0,05 po epizodi.
- **Prednost iz provjere učenja se nije prenijela:** +1,7 pp na trening požarima nije ostalo na
  novim požarima.

Nema aktivnog runa. TASK-051 čeka odluku tima o zatvaranju i sljedećem koraku.

## 2026-12-10 — v3 (ADR-076): agent nadmašuje `downwind` na provjeri učenja; puni run spreman

- **Provjera učenja v2 (ADR-075):** FAIL, 1 od 3. Agent uči (+6 pp iznad slučajnog izbora), ali
  ostaje na nivou `downwind`. Tačka povratka:
  [TASK_051_RESTORE_V2](research/TASK_051_RESTORE_V2.md), tag `task051-v2-downwind-level`.
- **v3 (ADR-076):** učenik K1e (`ent_coef` 0,03), 60.000 odluka, checkpoint svakih 10.240 odluka.
- **Provjera učenja v3:** **PASS, 3 od 3.** Na TRAIN slučajevima 0–119 agenti spašavaju
  15,6–15,7%, a `downwind` 13,97% (+1,6 do +1,8 pp).
  [Izvještaj](../reports/synthetic/task-051-learncheck-v3.json). Tag
  `task051-v3-beats-downwind`, kopija u `.local/backups/task-051-v3-beats-downwind/`.
- **Sljedeće:** puni run v3 u run-3 (~33–35 h, korisnikov terminal). Tek tu se C1 i C2 mjere na
  eval požarima 73000–73099.
- **Ograda:** rezultat važi za buldožere (postavka S2); s ručnim ekipama nema naučivog signala
  ([dijagnoza](research/TASK_051_DIAGNOSIS.md)). Svi pokušaji su u ADR-072–076.

## 2026-12-09 — dijagnoza, provjera signala (ADR-074) i v2 plan (ADR-075); čeka provjeru učenja v2

- **Provjera učenja v1 i podešavanje:** FAIL / NONE (ADR-072 dopuna, ADR-073 dopuna).
- **[Dijagnoza](research/TASK_051_DIAGNOSIS.md):** na zamrznutoj postavci ručne ekipe grade ~4
  ćelije linije po epizodi, a dobar izbor zavisi od neopaženog seeda širenja. Agent je naučio
  najbolji fiksni sektor i više od toga nema.
- **Provjera signala (ADR-074):** buldožer (S1, S2) daje uticaj (medijan najboljeg izbora ~27–29%
  naspram 4%). Druga odluka u 12 h je naučiva iz opažanja s trendom vatre (+2 do +3 pp iznad
  najboljeg fiksnog, donja granica > 0). Po pravilu je izabrana S2. U3 = 0, pa je očekivanje za
  C2 slabo.
- **v2 plan (ADR-075):** config `task-051-budget-learning-v2.json`, učenik K1; provjera učenja v2
  ide u run-2.

## 2026-12-08 (kasnije) — review prije treninga; provjera učenja pokrenuta (dopuna ADR-072)

- **Rizik:** s istim `PPO_SETTINGS` arhivski piloti nisu pokazali učenje (ADR-052, ADR-054,
  ADR-056). Prije punog runa od ~35 h zato ide provjera učenja: pravi poslovi `base-0..2`
  zamrznutog plana. Kriterij je upisan prije pokretanja i mjeri se samo na TRAIN požarima.
- **Bug popravljen:** fine-tune i kontrola nisu bili seedani, jer je `set_random_seed` išao prije
  `set_env`. Test sada traži isti `policy_digest` za dva ista fine-tunea.
- **Dijagnostika:** svaki trening piše `progress.csv` (entropija, KL, clip_fraction,
  explained_variance).
- **Novo:** runner opcija `--only` i skripta `scripts/task051_learncheck.py`.
- **RL testovi u `rl-venv` prolaze:** 24/24 `test_budget_learning` i 2/2
  `test_common_control_rl`, bez preskakanja.
- Zamrznuti config (`ef29c0bf…`) i uzorak nisu mijenjani.
- **Memorija** (nađeno pri pokretanju; nijedan broj se ne mijenja, testovi pokazuju identične
  epizode):
  - keš širenja (`log_q_cache`, ~250 MB po požaru) se oslobađa, pa u memoriji ostaje samo
    trenutni požar;
  - radnik učitava samo dio uzorka koji mu treba (train ili eval), a koordinator ne drži uzorak;
  - `slope_into` se ne čuva poslije učitavanja: train dio pada s 1.428 na 952 MB po radniku.
- **Uzorak:** 134 trening požara (376 slučajeva; 119 požara s barem jednom varijantom) i 65
  požara za ocjenu (95 slučajeva).
- **Izmjerena brzina:** ~0,57 s po odluci. Projekcija za puni run je ~30 h na 3 radnika.
- **Prvi pokušaj provjere učenja je prekinut:** Claude Code je zaustavio proces zbog malo
  slobodnog RAM-a nakon ~7.700 od 20.000 odluka po osnovi. Poslovi `base-0..2` kreću ponovo od
  nule.

## 2026-12-08 — plan TASK-051 zamrznut (ADR-072); trening nije pokrenut

- **Kod i testovi:**
  - `src/wildfire_rl/budget_learning.py` i `scripts/run_task051_budget_learning.py`;
  - testovi napisani prije koda, uključujući paritet pravila sa zamrznutim runnerom na
    B ∈ {1, 2, 4} i cijeli lanac poslova s nastavkom poslije prekida.
- **Nalaz:** kad se požar ugasi prije 36 h, `DispatchLineEnv.policy_view()` nema sat odluke.
  Pravila tada igraju no-op, kao zamrznuti runner. Okruženje nije mijenjano.
- **Timing pilot** (samo vrijeme, posebni seedovi), 3 radnika istovremeno: trening 0,73 s po
  odluci, ocjena 2,7 s po epizodi, oracle 442 s po požaru. Procjena je ~106 radnih sati, oko
  35 h. Korisnik je izabrao plan bez skraćenja, pa je granica 40 h.
- **Freeze:** [`configs/frozen/task-051-budget-learning-v1.json`](../configs/frozen/task-051-budget-learning-v1.json)
  (`ef29c0bf…`), [plan](research/TASK_051_PLAN.md), ADR-072. Trening kreće tek na korisnikov znak.
- **TASK-056 podaci (TRAIN 2018/2019) preuzeti na ovom računaru:**
  - FEDS perimetri i fireline (MD5 provjeren) i gridMET;
  - LANDFIRE za svih 98 TRAIN požara: fuel i teren su identični commitovanom izvještaju;
  - maske početnog stanja se razlikuju jer je taj izvještaj iz 2026-11-03, prije popravke
    ADR-029/030; commitovani izvještaj nije mijenjan.

## 2026-12-07 — tim je izabrao `dispatch` (ADR-070); PR-ovi spojeni; plan TASK-051 predložen

- **Merge:** `main` sada sadrži PR-ove #23, #24, #25, #29 i #28 (merge commitovi, posljednji
  `13df34a`). PR #26 (`timed`) je otvoren kao rezerva. Puni suite na `main`-u: 416 testova,
  jedini pad je poznati Windows-only `test_feds_crosswalk`.
- **Odluka (ADR-070):** platforma za TASK-051 je `dispatch`. `timed` je mjerno jači na svim
  osama: R1 +12,4 naspram +6,6 pp, headroom na B=4 32,3 naspram 14,8 pp, ~2,5× brži. Izbor je
  `dispatch` jer reaguje na budžet (donja granica R1 +2,2 pp) i mnogo je realniji model ekipe.
  [Sva mjerenja i razlog](research/PLATFORM_CHOICE.md). Faza 3 iz ADR-030 je zatvorena;
  zamjenjuje je TASK-051.
- **Plan TASK-051 (ADR-071, predloženo):** [ciljevi C1–C3](research/TASK_051_PLAN.md):
  - osnova naspram pravila;
  - fine-tune naspram osnove i kontrole iste dužine;
  - sigurnost kao uslov neinferiornosti.

  Plan ima nove seedove, 10 seedova treninga i ~47 CPU-sati bez učenika. Zamrzava se tek
  poslije timing pilota i odobrenja tima.
- **MaskablePPO radi na Windowsu:** `.local/rl-venv` po
  `requirements/rl-windows-py311.freeze.txt`; smoke test na `DispatchLineEnv` prolazi.
- **CA naspram SimFire-a (TASK-056):** [postojeći dokazi i plan](research/CA_VS_SIMFIRE_EVIDENCE.md).
  Na 61 stvarnom TRAIN požaru (arhiva, ADR-048) CA bliže prati novu površinu (greška 2.132
  naspram 6.642 ha) i malo bolje preklapanje (IoU +0,039 [+0,009; +0,070]). Ograda: SimFire je
  u postavci koja previše raste, a poređenje sa SimFire-om s niskim WAF-om nije urađeno.
  Preflight: svi ulazi su javni (~2,3 GB) i mogu se izgraditi na Windows računaru; SimFire
  traži Python 3.9 i C++ Build Tools.

Nema treninga, FEDS ishoda, VALIDATION-a ni TEST-a 2024.

## 2026-12-07 — review PR-ova #24–#29: obje alternative spremne za preregistraciju i trening

`main` = PR #22 (`f0840e2`). PR-ovi #23–#26, #28 i #29 su otvoreni; ništa nije spojeno ni
zatvoreno. Tim još bira `timed` (#26) ili `dispatch` (#28); plan merganja je nepromijenjen
([HANDOFF](../HANDOFF.md)). Review je dodao commitove na #24, #25, #29, #26 i #28; #23 nije diran.
- **#24:** testovi pinuju stvarni faktor vjetra bridgea (0,1) i tačno 4 odluke × 12 h;
  reference na arhivske ADR-ove su označene.
- **#25:** testovi za pravilo izbora, metrike i ograničenja `timed` ekipe. Izbor ADR-065 je
  pao na granici (`dispatch` ispao za −0,04 pp donje granice M1), pa `timed` i `dispatch`
  na tom uzorku nisu razdvojivi. Headroom 12,8 pp je mjeren na istom seedu.
- **#25, dijagnostika radnog vremena:** zamrznuti `timed` runner čuva minute koje ekipa ne
  iskoristi i troši ih kasnije. Ako se te minute gube, prosjeci se gotovo ne mijenjaju, ali
  donja granica M1 u fazi B pada s +0,12 na −0,17 pp, pa bi pravilo zadržalo `instant`. Na
  većim požarima TASK-053 budžetski efekat ostaje (+7,7 naspram +7,4 pp). Da li `timed`
  okruženje zadržava ovo ponašanje, bira preregistracija TASK-051.
- **#29:** medijan no-op rasta je 1.366 ćelija (ne 1.465); slučaj s −64% je `phaseb-71051-0`;
  prag od 500 ćelija važio je samo za originalni seed. Novo: `budget_response.spread_variant`
  za nove seedove širenja. R1 i odluka ADR-068 se ne mijenjaju.
- **#26 i #28:** ugovor v2 u oba okruženja (74 vrijednosti, s historijom smjena i ćelija
  linije po sektoru), filter `min_noop_new_cells`, testovi za vektorizovan rollout i
  MaskablePPO smoke (bez `sb3` se preskače) i izmjerena brzina.
  [Checklista za preregistraciju TASK-051](research/TASK_051_PREREG_CHECKLIST.md) je ista u oba.

Ispravke su zapisane kao dopune na kraju [DECISION_RECORDS](specs/DECISION_RECORDS.md)
(ADR-065, ADR-068 i ADR-066/069 v2). Ostaju odluke tima: platforma, sadržaj preregistracije
TASK-051, ko spaja, i da li TASK-051 zamjenjuje fazu 3 iz ADR-030 (ponovni trening na CA), koja
formalno još čeka odluku. Nema treninga, FEDS podataka, VALIDATION-a ni TEST-a 2024.

## 2026-12-06 — TASK-054: `dispatch` okruženje (ADR-069, PR #28, alternativa B za TASK-050)

[`DispatchLineEnv`](research/DISPATCH_CONTROL_ENV.md) je Gymnasium okruženje: `Discrete(9)`, budžet
B ∈ {0, 1, 2, 4}, opažanje od 57 vrijednosti, nagrada čiji je zbir tačno metrika faze B.
Model: prava native ekipa koja putuje, gradi i povlači se; mijenja izbor iz ADR-065 i traži novi ADR prije TASK-051. 10 testova potvrđuje bit-identičnu reprodukciju zamrznutog runnera
i izvještaja ADR-065. Ovaj PR je jedna od dvije alternative; ako se spoji, PR #26 se
zatvara ([HANDOFF](../HANDOFF.md)). Treninga nema.

## 2026-12-06 — TASK-053: budžet djeluje na većim požarima (ADR-067/068)

Otvoreni PR-ovi #23–#26, #28 i #29: #23–#25 i #29 su zajednička osnova, a #26 (`TimedLineEnv`) i #28
(`DispatchLineEnv`) su dvije alternative za okruženje TASK-050. Tim spaja tačno jednu;
redoslijed i šta zatvoriti su u [HANDOFF](../HANDOFF.md). Starije sekcije ispod opisuju stanje na svoj datum
(npr. „PR #22 nije mergean" više ne važi: spojen je 2026-12-06).

Prije TASK-051 je urađena preregistrovana provjera na 36 većih sintetičkih požara (no-op rast
≥ 500 ćelija). Najbolji plan se bira na jednom seedu širenja i ocjenjuje na drugom.
[Plan i rezultat](research/BUDGET_RESPONSE_CHECK.md).
- **R1 (B4 − B1, drugi seed): +12,4 pp [+5,8; +20,0].** `timed` reaguje na budžet, pa TASK-051
  ostaje na `timed`, s filterom većih požara.
- **Medijan R1 je samo +1,0 pp:** efekat nosi dio požara.
- **Najbolji B=1 sektor se slabo prenosi na drugi seed** (28,2% → 2,8%). Dio headrooma je
  sreća jedne realizacije, ne naučiv signal.
- 24 od 60 seedova je isključeno po pravilu rasta.
- **Naknadno, opisno:** `dispatch` na istih 36 požara daje R1 +6,6 pp [+2,2; +12,2], otprilike
  upola manje od `timed`, i ~3× je sporiji. `instant` nije pokrenut.

Nema učenja, FEDS podataka, VALIDATION-a ni TEST-a 2024.

## 2026-12-06 — TASK-048 faza B: platforma za studiju budžeta izabrana (ADR-065)

Sve tri opcije iz ADR-063 su isprobane na istih 59 sintetičkih požara (6.372 epizode,
CRN, 48 h + 12 h). Plan i pravilo su zamrznuti prije ishoda (ADR-064).
[Plan, rezultat i tumačenje](research/CA_PHASE_B_COMPARISON.md).

- **Izbor: `timed` (opcija b).** Linija se gradi brzinom jedne ekipe tokom smjene od 12 h,
  na 4 ćelije od fronta.
  - Budžet ima mjerljiv efekat: `downwind` B4−B1 = +1,7 pp [0,1; 3,8].
  - Headroom za izbor sektora je 12,8 pp.
- **`dispatch` (opcija a) je tijesno drugi.** M1 [−0,04; 3,0] nije prošao; 153 bliska
  susreta, 0 gubitaka. Ostaje razvojni kandidat.
- **`instant` (sadašnji bridge) je optimističan:** oracle 45,6% naspram 19,9% za `timed`.
  Veći dio razlike dolazi od udaljenosti linije od fronta.
- **Usklađivanje (c):** obavezni su jedan faktor vjetra (P-12, efekat 566%), isti CRN seed
  (P-13, 54%) i isti raster (P-10, 47%, mehanizam su slučajni brojevi). Urbano (P-11) ne
  mijenja rast na ovom uzorku.
- **Budžet slabo mijenja ishod na malim sintetičkim požarima.** Sljedeći plan mora to uzeti
  u obzir.

Nema učenja, VALIDATION-a ni TEST-a 2024. Rezultat je sintetički, ne fizička validacija.

## 2026-12-06 — TASK-048 faza A: paritet CA kontrole zapisan (ADR-063, predloženo)

[Specifikacija](research/CA_CONTROL_PARITY.md) poredi native CA (roster jedinica, satne
odluke, gradnja, sigurnost) i common-control bridge (B=1, trenutna linija, 4 × 12 h).
Ima 17 redova razlika (P-01–P-17), a 19 karakterizacijskih testova fiksira sadašnje ugovore.
Kod, dinamika, nagrada i opažanja nisu mijenjani, i nema novih brojki o politikama.

- Urbano (91) u bridgeu nije gorivo, pa TASK-007 tamo nije mjerljiv.
- Isti stvarni požar ima drugi vjetar, izrez, seed i rep u dva CA puta.
- Opažanje vremena: native vidi trenutno, bridge prethodno.

Dalje: tim bira opciju faze B u ADR-063. Treninga nema; VALIDATION i TEST 2024 su zatvoreni.

## 2026-12-01 — stanje nakon dokumentacijske provjere

[TASK-049/ADR-062](research/ACTION_VALUE_ROBUSTNESS.md) je posljednja završena
istraživačka provjera. Zamrznuti CA model na tri širenja daje 10,76% spašene
naplaćene površine prema 8,70% najjače reference, ali rezultat po širenju varira:
replika 1 daje 5,24% prema 12,43%. LOO na 61 TRAIN slučaju daje CA 14,15% prema
11,09%, a SimFire 2,21% prema 7,30%. Near/better kriteriji nisu prošli. To su
razvojni simulatorski nalazi; nema nezavisnog holdouta, fizičke validacije,
potvrđene RL prednosti ni dokaza adaptacije budžetu.

Audit TASK-049 je PASS za 1.386 mask-score ishoda, 48 zamrznutih odluka i 122
fold modela. Moderne/core/knowledge provjere, CLI i strict knowledge checker su
prošli. Legacy Python 3.9 suite je ispisao 344 uspješna testa, ali se zaglavio pri
gašenju; PID je zaustavljen sa SIGTERM-om (exit 143), pa se ne tvrdi uredan exit 0.
Nema aktivnog računanja.

Rezultati i kompaktan izvještaj su na `codex/action-value-pilot` (commit
`f14c35e5`, pushan). `main` i PR #22 nisu promijenjeni niti mergeani. Sljedeći
predloženi posao je TASK-048: prvo specifikovati CA native-control/budget parity;
to nije odobren novi trening. Detalji i granice su u [NEXT_SESSION](NEXT_SESSION.md)
i [BACKLOG](BACKLOG.md). TEST 2024 i stvarni VALIDATION ostaju zatvoreni.

## 2026-11-28 — šira provjera CA nalaza završena

[TASK-049/ADR-062](research/ACTION_VALUE_ROBUSTNESS.md): zamrznuti CA model kroz
tri širenja na istih14pozitivnih požara daje10,76% prema8,70% najjače reference.
Jedno širenje je znatno slabije (5,24% prema12,43%). LOO na svih61TRAIN, primarno
istih53pozitivnih: CA14,15% prema11,09%, SF2,21% prema7,30%. CA pozitivan razvojni
prosjek opstaje, ali intervali ne prolaze near/better uslove; nema nezavisnog
holdouta, potvrđene RL prednosti, fizičke validacije ili adaptacije budžetu.
Puni posao138,93s i audit1386mask-score ishoda/122folda PASS. Testovi344pinned assertionsOK (shutdown hang, zaustavljen exit143);329modern(3skip)/266core(35skip),15knowledge,CLI/strict uredno PASS. Nema aktivnog računanja.
Grana ostaje `codex/action-value-pilot`; PR22/main nisu mijenjani i nema mergea.

## 2026-11-28 — TASK-049 šira provjera u pripremi

[Plan ADR-061](research/ACTION_VALUE_ROBUSTNESS.md): korisnik odobrava provjeru
zamrznutog CA modela kroz još dvije realizacije i istog algoritma kroz LOO61 na
oba backend-a. Bez novog kandidata ili realnih holdouta. Plan6edb724c prije koda
i novih ishoda; sedam novih testova za odvajanje foldova/agregaciju PASS.
Novi nalaz se ne tvrdi prije potpunog audita. PR22 ostaje neizmijenjen.

## 2026-11-28 — action-value pokušaj završen, pozitivan CA prosjek

[TASK-047 dopuna / ADR-060](research/ACTION_VALUE_PILOT.md): CA selektor 14,74%
spašene charged no-op površine prema najjačoj referenci 9,49% (155,4% učinka).
SimFire 2,40% prema 11,29%. CA bira šest smjerova i dva puta no-op; nije PPO.
Opisni CA raspon prema max-reference [−10,42; +9,96] pp: frozen near/better kriteriji
ne prolaze. Isti ranije istraženi TRAIN45/16, primarno 14 zajedničkih požara;
nema fizičke validacije ili potvrđene RL/budget prednosti. Puni run 4,23 min,
337 pinned / 322 modern (3 skip) / 259 core (35 skip), CLI/knowledge/audit PASS.
Nema aktivnog računanja. Nova grana je zasebna, PR22 neizmijenjen i nije mergean.
Ovaj pokušaj zatvoren bez dodatnog kandidata; realni holdouti ostaju zatvoreni.

## 2026-11-24 — manja grana spremna za provjeru

[Opseg, nalazi i komande](research/CA_CORE_INTEGRATION.md), ADR-058. `codex/ca-core-integration` kreće izmaina
i nosi samo runtime jezgru/testove i kompaktan rezultat. Arhiva c4062a84 ostaje.
TASK046 završen18,49min; SF5,11%/CA6,36%, oba kriterija false. Nema aktivnog treninga.
Sljedeće je review manje grane i odluka o mergeu, potom poseban CA control/native parity
ugovor; bez novog optimizer testa ili automatskog treninga. TEST2024/noviVALIDATION zatvoreni.
Raniji zapisi ispod su historija i ne predstavljaju aktivne zadatke.


## Historijski pregled — 2026-11-12: analiza nakon faze 2

Harun je nakon ADR-032 postavio pet pitanja; odgovori su u
[pregledu 2026-11-11](research/review-2026-11-11/SUMMARY.md). Nijedan trening nije pokrenut,
VALIDATION nije ponovo korišten, TEST 2024 nije otvoren. Nove brojke su samo iz TRAIN fajlova,
plus jedan probni SimFire run na TRAIN-u (da li vatra prelazi liniju).

- **Literatura** (22 rada, uz arXiv 2512.06102): RL pobijedi dobru heuristiku samo kad ga ona
  prvo nauči, i to tijesno; uspješni radovi imaju 5–50× više epizoda i uglavnom jedan teren.
  Rezultat ADR-032 (bez dokazane razlike) je očekivan.
- **Kratke epizode nisu vjerovatni uzrok.** FEDS je svaki TRAIN požar pratio najmanje 108 h;
  48 h je izbor zbog gatea. Vjerovatniji uzroci: slab signal, premalo treninga (72 PPO
  ažuriranja), mali prostor za dobitak jedne linije, i opservacija koja možda ne određuje
  najbolji smjer.
- **Šta se modeluje.** U SimFire-u samo jedna trenutna linija ručne ekipe (~1,26 km) po odluci;
  nema aviona, vode ni vozila. U probi na TRAIN-u (`advancing_front`, B=4) nijedna ćelija linije
  nije izgorjela; vatra ide oko krajeva.
- **Šta je stvarno.** Iz stvarnih požara dolaze početno stanje, gorivo, reljef i vrijeme;
  logika širenja je SimFire-ov Rothermel model; iz podataka je pravilom gatea izabran jedan par
  WAF/ROS od 17 kandidata.
- **Optimizovane heuristike** su prava vrsta pristupa, ali bez dokaza o dobitku; prostor je u
  izboru smjera za konkretan požar.
- **Otvoreno:** linija se u SimFire-u računa kao spašena površina (do ~26 ha po liniji na B=1);
  odluka prije bilo kakve optimizacije. Dokumentacija na sedam mjesta zaostaje za kodom
  ([INTERVENTIONS §5](research/review-2026-11-11/INTERVENTIONS.md)).
- **Dalje:** TASK-028–030 (naplata linije, iscrpna B=1 tablica na TRAIN-u, offline ocjena), uz
  Harunovo „da“. Faze 1 i 2 su u `main`-u (PR #17, #18); PR #19 (ovaj pregled) čeka merge.

## Najnovije — 2026-11-10: faza 2 je završena, PPO se ne razlikuje od jednostavnih pravila (ADR-032)

Benchmark i studija budžeta u SimFire-u na zamrznutom zapisu iz faze 1, po ADR-030 §4, bez
izmjena nakon rezultata. Grana `f/task-026-stage-2`, PR čeka korisnikov merge.

- **Trening.** 10 seedova (11–20): osnovni PPO na B=2 i tri fine-tunea po seedu, ukupno 40
  politika i 171,360 odluka na 98 TRAIN požara.
- **Zaključano prije VALIDATION-a.** Najbolja TRAIN heuristika na B=2 je `advancing_front`
  (−194.4 ha prema no-opu; `downwind` −187.7). Izbor i hashovi 40 modela su commitovani prije
  jedinog VALIDATION benchmarka.
- **Šest primarnih testova: nijedan ne odbacuje nultu hipotezu.** Osnovni PPO minus nasumična
  legalna linija: −5.5 / +13.6 / +40.4 ha na B=1/2/4. Osnovni PPO minus `advancing_front`:
  −14.9 / −2.1 / −36.8 ha. Svi intervali uključuju nulu; najmanji Holm p je 0.145.
- **Fine-tuning po budžetu** ne daje mjerljiv dobitak.
- **Prema no-opu** (samo provjera): svaka porodica politika u prosjeku spali manje, 0.3–8% od
  prosjeka no-opa (3,464 ha po požaru). `downwind` je najbolji na svakom budžetu.
- **Linija spali više od no-opa** u 48 od 2,379 epizoda s linijom (2.0%), na 3 od 20 požara.
- **Šta su politike naučile.** Sedam od deset osnovnih politika u svakoj epizodi kreće istim
  smjerom, bez obzira na požar; 40 politika daje 10 različitih ponašanja, a tri fine-tune
  politike nikad ne postave liniju.
- **Granice.** 20 VALIDATION požara i široki intervali (oko ±100 ha na B=2), pa „ne razlikuje
  se“ nije isto što i „nije bolji“. Tri od šest procjena mijenjaju predznak kad se izostavi
  scenarij s najvećom apsolutnom razlikom u tom poređenju. Rezultat važi za free-burning
  zapis iz ADR-031 i nije dokaz o stvarnom gašenju.
- **Dalje.** Faza 3 ne kreće bez korisnikove odluke o glavnom simulatoru i o observationu u
  sintetičkom CA. TEST 2024 je zatvoren.
- **Dokazi.** [ADR-032](specs/DECISION_RECORDS.md), EXP-020,
  [analiza](../reports/real-fire-data/feds-simfire-budget-benchmark-adr030-v1.json),
  [zapis o pokretanju](../reports/real-fire-data/feds-simfire-budget-run-record-adr030-v1.json),
  [grafikon](../reports/real-fire-data/feds-simfire-budget-benchmark-adr030-v1.png).

## 2026-11-09: faza 1 je prošla (ADR-031)

Prvi gate na ispravljenim ulazima (vrijeme `7a51aadd…`, manifest `013be9a1…`), po pravilu
iz ADR-030 §3 koje nije mijenjano nakon rezultata. Grana `f/task-026-stage-1`, PR čeka
korisnikov merge.

- **TRAIN gate: PASS.** 17 fiksnih kandidata × 98 požara, svi bez grešaka. Prolazi 8 od 17;
  7 pada zbog dodira s rubom mape, 2 zbog IoU rasta ispod elipse.
- **Izabrano i zamrznuto: WAF 0.10 / ROS 1.0.** Na 82 rastuća požara srednji IoU rasta je
  0.0958 prema 0.0258 za elipsu, bez dodira s rubom. SimFire je bolji od elipse na 59 od 82.
  Zapis: `configs/frozen/feds-simfire-growth-gate-freeze-v1.json` (sha256 `7639e3a9…`),
  dodan u allowlist u istom commitu, prije VALIDATION-a.
- **VALIDATION, jednom.** 20/20 bez grešaka i bez dodira s rubom; na 18 rastućih IoU rasta
  0.0983 prema 0.0278. Nije korišten za izbor.
- **Elipsa je niska letvica.** Do +48h dodaje u prosjeku 23 ćelije, a rastući požari su
  u FEDS-u dobili 1,219. Prolazi i kandidat bez vjetra (WAF 0, 0.0545). Na rastućim požarima
  izabrana postavka raste 1.8× više od opaženog.
- **Granice.** Oba IoU rasta su ispod 0.10. Na 16 nerastućih TRAIN požara no-op dodaje u
  prosjeku 8,976 ha više nego što je FEDS opazio do +48h, a srednja apsolutna greška
  površine je 4,120 ha (persistence 2,371 ha). PASS znači da SimFire smješta rast bolje od
  fiksne elipse; nije fizička validacija ni kalibracija simulatora.
- **Dalje.** Faza 2 je izvedena s ovim zapisom (gore, ADR-032). Merge i faza 3 ostaju
  korisnikovi; TEST 2024 je zatvoren.
- **Dokazi.** [ADR-031](specs/DECISION_RECORDS.md), EXP-019,
  [TRAIN gate](../reports/real-fire-data/feds-simfire-train-growth-gate-v1.json),
  [VALIDATION](../reports/real-fire-data/feds-simfire-validation-growth-gate-v1.json).

## 2026-11-09: rezultati ADR-022–028 nevažeći do ponovnog pokretanja (ADR-029)

- **Greška u podacima.** gridMET uzorkovanje je za svaki požar u godini koristilo ćeliju
  prvog požara te godine: 97/99 TRAIN i 19/20 VALIDATION požara imalo je tuđe vrijeme
  (medijan 782 km). Ispravka je u PR #3 (lokalna regeneracija: 118 ćelija za 119 požara,
  najviše 2,8 km).
- **Posljedica.** SimFire gate (ADR-022–024), validacija, benchmark i studija budžeta
  (ADR-024–027) i test CA politika na 119 požara (ADR-028) nisu važeći zaključci.
  Sintetička provjera na proceduralnim požarima (ADR-028, seedovi 0–255) ne koristi gridMET,
  ali ima druge greške (napredak linije, ćelije linije kao "spašene").
- **Stanje grana.** PR-ovi #3–#5 su spojeni u `main` merge commitima kao historija; grane
  ostaju. Ispravke idu kao novi PR-ovi (TASK-021–024), zatim odluke (TASK-025) i ponovno
  pokretanje (TASK-026). Plan: [NEXT_SESSION](NEXT_SESSION.md), odluka: ADR-029.
- **Ispravke spojene (2026-11-09).** TASK-021–024 su nezavisno revidirani, popravljeni i
  spojeni (PR #8, #9, #11, #12); 223 testa prolaze lokalno, CI `numeric` provjerava tačan
  spisak preskočenih. Faza 1 čeka TASK-027, novi gridMET fajl i nalog.
- **TASK-027 (2026-11-09, grana `f/task-027-feds-utc-dedup`).** Manifest ima jedan zapis po
  FEDS požaru: 98 TRAIN i 20 VALIDATION (columbus isključen). FEDS `t` nije UTC nego oznaka
  VIIRS prolaza u lokalnom sunčevom vremenu; korisnik je izabrao preračun 01:30/13:30 lokalno
  → UTC po dužini (dopuna ADR-030). Novi gridMET fajl je napravljen lokalno (sha256
  `7a51aadd…`, 118 ćelija za 118 slučajeva, svi s `pre_start`); hash je u
  [coverage reportu](../reports/real-fire-data/feds-gridmet-weather-coverage-v1.json).
  Spojeno kao PR #15. Faze 1 i 2 agent smije pokrenuti sam (faza 2 samo ako faza 1 prođe;
  dopuna ADR-030, [handoff](HANDOFF_STAGE_1_2.md)). Faza 1 je izvedena (gore, ADR-031).
- **Odluke za ponovno pokretanje (ADR-030).** Gate na IoU rasta prema downwind elipsi,
  vrijeme prethodnog segmenta u observationu, linija neovisna o koraku, 10 seedova i
  poređenje s nasumičnom linijom; ponovno pokretanje ide u tri faze uz nalog za svaku.


## Najnovije — 2026-11-05: sintetički CA trening (ADR-028)

Korisnik je 2026-11-04 tražio da se agent trenira samo na sintetičkim požarima, uz
fizička ograničenja jedinica, a da se stvarni podaci ostave za test. Rad je na grani
`codex/synthetic-ca-training`, izvedenoj iz `codex/overnight-steps-5-8`; ništa nije spojeno.

- **Okruženje.** Vlastiti CA ([spec](research/SYNTHETIC_CA_ENV.md)):
  - vjerovatnoća paljenja po tipu goriva (Anderson 1982), uz vjetar, nagib, vlagu i
    dnevni ciklus;
  - ručne ekipe i dozeri s brzinama iz PMS 410-1 (bez teleportacije);
  - kontrafaktualna nagrada protiv no-op rollouta na istim slučajnim brojevima;
  - LCES povlačenje, kazna za bliske susrete i velika kazna za izgubljenu jedinicu.
- **Trening.** PPO od nule (main-1) nije dostigao heuristiku. Plan B (imitacija
  direct_flank, pa PPO) dao je zaključanu politiku `policy-v1`.
- **Sintetička provjera (0–255).** policy-v1 je izjednačen s najboljom heuristikom
  (FAIL po preregistrovanom kriteriju) i jasno bolji od no-op (+0.10 povrata).
- **Stvarni slučajevi (119, jednokratno, simulirani ishod).** policy-v1 čuva 12% više od
  no-op (CI [8.9%, 15.4%]). Sačuvana površina je jednaka kao kod bočnog napada, uz upola
  manje bliskih susreta.
- **Jaz kalibracije.** Medijan IoU na 48h je 0.27–0.30; simulator uglavnom prerasta
  stvarne (gašene) požare.
- **Granica tvrdnje.** Rezultati su simulatorski i nisu dokaz o stvarnom gašenju.
- **Gdje su detalji.** ADR-028 i dopune, EXP-015–017, [izvještaji](../reports/synthetic/index.md).

## Najnovije — 2026-11-04: koraci 5–8 izvedeni (noćni samostalni rad)

Korisnik je 2026-11-03 tražio samostalan rad kroz korake 5–8 bez pitanja, uz nastavak
kao eksploratorni rad ako gate ponovo padne. Rad je na grani `codex/overnight-steps-5-8`,
izvedenoj iz `codex/fireline-simfire-benchmark` (PR #3); ništa nije spojeno.

**Korak 5 — kalibracija (FAIL).** Ulazi su ponovo izgrađeni na drugom računaru i
bajt-identični su commitanim hashovima; WAF .01 run reproducira ADR-022 tačno.
[Dijagnoza](../reports/real-fire-data/feds-simfire-train-noop-diagnosis-v1.json): IoU
deficit dolazi iz požara koji u FEDS-u gotovo ne rastu; na brzo rastućim SimFire već
pobjeđuje persistence. Preregistrovana 3×3 mreža (ROS × WAF, ADR-023) nije prošla; najbolji
kandidat ROS .35 / WAF .05 (IoU .5266 prema .5343) je zamrznut kao `FAIL_exploratory`, ali
praktično ne širi vatru (medijan 0 novih ćelija za 48h).

**Korak 6 — validation.** Validation rasteri (20/20) su preuzeti; preuzimanje je krenulo oko minutu prije freeze commita, ali ništa nije simulirano ni skorirano prije njega (ADR-024). Validation rezultati su dobijeni poslije pada gatea i nisu korišteni za izbor kandidata, parametara ni odluku o gateu. Svaki
zamrznuti zapis skoriran jednom ([izvještaj](../reports/real-fire-data/feds-simfire-validation-noop-v1.json)):
gate freeze IoU .5419 prema persistence .5432 (FAIL); free-burn stress zapis (WAF .01 /
ROS 1.0, ADR-024) IoU .5452 i 1,275 ha prema 1,502 ha, pa prolazi strogo pravilo samo na
VALIDATION-u. Zbog pada na TRAIN-u i 20 slučajeva to nije dokaz kalibracije.

**Korak 7 — intervencije i benchmark (ADR-025).** Jedinica budžeta = smjena ekipe od 20
ljudi = linija od 7 ćelija (~1.26 km), uz NWCG raspon učinka. Linija se postavlja 360 m
ispred vodećeg dijela fronta u izabranom sektoru. Četiri heuristike (no-op, random,
downwind, advancing-front) dobijaju istu opservaciju i masku kao PPO. Upareni benchmark
provjerava determinizam na B=0.

**Korak 8 — prilagodba budžetu (ADR-026/027), na stress zapisu.** 5 seedova × (osnovni PPO
na B=2 + fine-tune na B=1, B=4 i kontrola B=2) = 20 modela; 1,920 uparenih VALIDATION
epizoda. No-op dodaje 324 ha po požaru. Zamrznuti osnovni PPO smanjuje štetu kod B=2 i
B=4 (−16.6 i −19.7 ha, dvoslojni 95% CI ispod nule); kod B=1 je efekat (−5.1 ha) granični.
**Fine-tuning po budžetu nema mjerljive koristi** (−0.4 i +0.6 ha prema osnovnom; +0.9 i
−1.6 ha prema kontroli), ali s 5 seedova se efekti od oko ±12–20 ha ne mogu isključiti
(ADR-027 dopuna). Ni na 99 TRAIN požara fine-tuning ne pomaže, pa to nije overfitting nego
slab signal budžeta. Downwind heuristika (−28 ha za B=2/4) je jednako dobra ili bolja.
[Sažetak](../reports/real-fire-data/feds-simfire-policy-benchmark-v1.json),
[grafikon](../reports/real-fire-data/feds-simfire-policy-benchmark-v1.png).

**Granice.** Sve su to simulatorski rezultati na nekalibrisanom free-burn scenariju, ne
fizička validacija niti dokaz stvarne koristi gašenja. Većina simuliranih požara se ugasi
u prvih 12h, pa veći budžet rijetko ima gdje da se potroši. Prioritetna područja (TASK-007)
nisu rađena. TEST 2024 je i dalje zatvoren.

## 2026-11-03: SimFire/FEDS data i runtime setup



Korisnikov benchmark pravac ostaje SimFire + FPA-FOD/FEDS-CONUS, uz FLE/ICS-209 kao
ograničeni post-hoc kontekst. Originalna 60-case FPA-FOD kohorta, ponovljena nad
lokalnim checksum-verifikovanim FEDS arhivama, ima 19/40 train i 7/20 validation
slučajeva; zato ne prolazi prag 20/8.

Da se ne dodaje jedan požar post-hoc, napravljena je eksplicitno dokumentovana šira
kandidat-kohorta iz cijelog sačuvanog FPA-FOD screen okvira za iste dozvoljene godine:
208 train zapisa (2018/2019) i 56 validation (2023). Uz nepromijenjeno FEDS spajanje,
99 train i 20 validation slučajeva imaju jedinstven početni match i ≥2 uzastopna 12h
stanja; svih 119 imaju punih pet 12h stanja od početka epizode do +48h. Pre-agent data
coverage gate za taj revidirani okvir je **PASS**. Candidate frame uključuje samo
prijavljene požare ≥5.000 acres u deset zapadnih država, zato nije reprezentativan za
sve požare; završna površina/MTBS ne ulaze u FEDS ID spajanje ni agentovu informaciju.

FEDS `lf_perimeter` i `lf_fireline` arhive za 2018/2019/2023 su checksum-verifikovane.
Aktivni front je dostupan na tačnom početnom vremenu za svih 119 epizoda (99 train,
20 validation). Geometrijski preflight potvrđuje da cijeli početni obod/front stane u
256×256×180m mapu za 119/119 slučajeva. U gridMET-u su uzorkovana četiri 12h forcing
intervala za svaki slučaj (396 train, 80 validation); wind-adjustment faktor nije
izabran. Test 2024 nije preuzet ni učitan.

Python 3.9.25 SimFire venv je postavljen u ignorisanom `.local/simfire-venv`; svih 85
paketa prolazi `uv pip check`. LANDFIRE fuel/elevation i FEDS početne maske su preuzeti
i provjereni za **99/99 train** slučajeva. Njihov coverage report bilježi SHA-256 za 198
GeoTIFF-ova. Validation rasteri ostaju odloženi dok se train parametri ne zaključe.
60-min demo-weather integration smoke radi, ali nije historijska validacija.

Dodani su 48h no-op runner i metrički helpers. Jedan TRAIN Plateau pilot pokazuje oštar
WAF prag: 0.20–0.60 daje 61.56 ha (tri nova rastera, IoU .64) naspram 71.28 ha opaženih;
0.65 daje 1,244 ha u prvih 12h, a 0.75–1.0 višestruko više i dodiruju rub do 48h.
Taj pilot nije bio cohort-level gate. Testni interni korak od 5 minuta čuva 90-min
ćelijsko trajanje kao 18 update-a; visoko-šireći 48h pilot trajao je oko 40 sekundi.

### TRAIN-only no-op screening — završeno, gate FAIL

Osam WAF kandidata pokrenuto je na svih 99 TRAIN slučajeva, svaki kroz 48h i četiri
poređenja (396 case-timepointa po kandidatu), uz isti 5-min interni korak i seed=0.
Svaki run je završio 99/99 slučajeva bez greške. Future FEDS obodi učitavani su tek
nakon simulacije i korišteni samo za post-hoc scoring. Referentne metode su početna-mask
persistence i unaprijed definisana 2:1 downwind elipsa.

| WAF | Mean IoU | Mean apsolutna greška površine (ha) | Rubni kontakti |
|---:|---:|---:|---:|
| 0.0000 | 0.4768 | 2,263.1 | 0 |
| 0.0025 | 0.4769 | 2,265.0 | 0 |
| 0.0100 | 0.4769 | 2,262.1 | 0 |
| 0.0250 | 0.4679 | 2,314.2 | 0 |
| 0.0500 | 0.4386 | 2,483.8 | 0 |
| 0.1000 | 0.3854 | 3,360.1 | 1 |
| 0.2000 | 0.2984 | 7,176.8 | 22 |
| 0.6050 | 0.1425 | 27,624.2 | 157 |

Persistence ima mean IoU **0.5343** i mean area error **2,351.7 ha**; elipsa ima
**0.5308** i **2,346.6 ha**. Nijedan WAF nije nadmašio obje reference po oba kriterija
uz nula rubnih kontakata. Zato **TRAIN no-op gate nije prošao** i WAF/timebase nisu
zaključani. Najniži WAF-i su nešto bolji po površinskoj grešci, ali gube oko 0.054
mean IoU prema objema referencama. Detaljni receipt i hashovi su u
[TRAIN no-op screen reportu](../reports/real-fire-data/feds-simfire-train-noop-screen-v1.json);
raw 1MB izlazi svakog kandidata ostaju ignorisani u `.local/`.

Jedna timebase osjetljivost za WAF 0.01 na 1-min koraku takođe završila je 99/99 bez
grešaka i rubnog kontakta; mean IoU .4771 naspram .4769 na 5-min koraku (razlika
.0003). Nalaz je praktično isti, pa 3/10/15-min koraci nisu pokretani; interni korak
ostaje neizabran.

Korisnik je tražio da može trenirati bez novog setup ciklusa. Dodani su TRAIN-only
Gymnasium/MaskablePPO adapter i CLI nad 99 dostupnih TRAIN epizoda: 48h/four 12h odluka,
budžet, no-op i osam kratkih sektorskih fireline akcija. Potvrđeni su reset/step na
stvarnom Plateau inputu, fiksni horizont nakon gašenja vatre, te četiri budžet/šteta
regresijska testa. Dodatni TRAIN action smoke sa budžetom 1 postavio je legalnu
fireline akciju, potrošio jednu jedinicu i završio sva četiri koraka. Završio je bounded
smoke od 64 PPO koraka; checkpoint je sačuvan i ponovo učitan, pa je odrađen dodatni
4-korak TRAIN rollout na
`fpa-fod-400500346-south`. Checkpoint i receipt su samo u ignorisanom
`.local/feds-ppo-smoke-waf-0.605-64steps/`. WAF se mora eksplicitno zadati i ostaje
provisional.

Završna QA: SimFire Python 3.9 suite 65/65 PASS; project Python 3.12 suite 62 PASS uz
9 optional-dependency skips; strict knowledge validation 69 Markdown PASS; CLI smoke,
85-package `uv pip check` i `git diff --check` PASS.

**Research gate je pao na TRAIN no-op poređenju:** prije validacijskih mapa treba
dijagnosticirati zašto SimFire prostorni rast zaostaje za obje reference i definisati
novi zajednički kandidat. Validation rasteri nisu preuzeti; 2024 TEST ostaje zatvoren.
Tehnička PPO putanja radi, ali duži policy trening/benchmark nije mjerodavan dok gate ne
prođe. Komande i ograničenja su u
[environment record](research/SIMFIRE_ENVIRONMENT.md),
[ADR-022](specs/DECISION_RECORDS.md), [NEXT_SESSION](NEXT_SESSION.md) i
[TRAIN reportu](../reports/real-fire-data/feds-simfire-train-noop-screen-v1.json).

Rad je izolovan na `codex/fireline-simfire-benchmark`, izveden iz `main`. Tri
necommitovane izmjene u glavnom checkoutu i stara `research/cfsds-train-qc` grana su
sačuvane. U ovoj grani nema tuđih report fajlova, sirovih arhiva, model težina ili
long-running treninga.

## Historijski status — CFSDS/Firehose, 2026-10-30

Sadržaj ispod ovog naslova dokumentuje raniji CFSDS/Cell2Fire track i runtime rad.
Njegovi nalazi nisu prošireni na novi SimFire/FEDS benchmark.

## Baza znanja u repozitoriju
Repo je OKF 0.2 bundle s [root indeksom](../index.md),
[sažetim kontekstom](../knowledge/project-context.md), [mapom koda](../knowledge/code-map.md)
i [pravilima održavanja](../knowledge/maintenance.md). Dokumenti imaju tipove,
lowercase indekse i navigaciju; agent ulazi dijele isti AGENTS kontekst. Zaseban
knowledge checker/CI čuva strukturu i lokalne linkove. Migracija ne zatvara dataset
refinement niti uvodi naučnu/humanu verifikaciju sadržaja.
Provjera: [63 Markdown fajla, 15 knowledge testova i clean-clone dokaz](../reports/knowledge-validation.json).
Osnovni aplikacijski paket i dalje nema dodatne zavisnosti; PyYAML je samo knowledge alat.

## Lokalni workspace
Trenutni projektni checkout je repo root na grani `feature/project-bootstrap`, koja
odgovara `origin/feature/project-bootstrap` na commitu `1499890`. `main` je i dalje na
početnom commitu; feature grana nije spojena. U ovom workspaceu nema zasebnog nested
`.worktrees/project-bootstrap/` checkouta: aktivna grana je na root putanji. Runbook za
čiste klonove i lokalno ignorisane artefakte je u
[workspace layout dokumentu](../knowledge/workspace-layout.md).
[Provjera preseljenja](../reports/workspace-relocation.json): 13,246 ne-venv fajlova
i 11 backup fajlova sa istim hashovima, 19 sačuvanih verzija paketa, ispravljene
lokalne venv putanje, 26 aplikacijskih/15 knowledge testova i 64-file OKF provjera.

## Najnoviji pomak
**Cell2Fire je kompajliran i oba postojeća 20×20 Firehose PPO checkpointa rade.**
Izvršeno je 12 kratkih inference rollouta, bez treniranja, u odvojenom Linux ARM64
kontejneru sa SB3/contrib 1.5.0 i Gym 0.21.0. Runtime gate je prošao.

- Isti input/seed ponavlja kompletan niz akcija/state hashova; drugačiji C++ seed mijenja širenje.
- Budžet B=8 se poštuje; zatim no-op do simulator done. Težine ostaju nepromijenjene.
- Svi subprocess returncodeovi su 0. Kontrole: no-action, min-L2, max-L2 i dva checkpointa.
- Zabilježen input hash, izvorni commitovi, model hashovi, verzije i Docker image ID.
- Dataset card: 141 fajl, 400 ćelija (307 gorivih), 130 weather fajlova sa po 8 redova.

## Izabrani real-fire podaci i stvarni pilot — 2026-10-30

Odabrana je **Canada + CFSDS v1.1 + Canadian FBP/Cell2Fire** jer najbolje odgovara
postojećem simulatoru i 20×20 agentu. CFSDS v1.1 ima 5,435 kanadskih požara za
2002–2024, 90 m satelitski interpolisanu dnevnu kartu gorenja. Službeni CFSDS rad
opisuje MODIS/VIIRS hot-spot interpolaciju; noviji W.I.S.E. rad ponavlja da je za
kompatibilan no-action benchmark potrebno znatno strože birati događaje. [CFSDS rad](https://doi.org/10.1038/s41597-024-03436-4), [W.I.S.E. procjena](https://doi.org/10.1071/WF26072).

Preuzeto je 23 godišnja ZIP para 2002–2024 (102,405,239 bajtova ukupno) lokalno u
Git-ignorisan `data/raw/cfsds-v1_1`; datoteke su provjerene prema OSF manifestu. Prvi
screen za godine 2014–2024 pregledao je 3,141 događaj/82,015 dnevnih redova i
zadržao najviše pet geometrijski pogodnih događaja po godini: ukupno 44, podijeljena
po godini požara u 20 train, 9 validation i 15 test kandidata. Ovaj spisak nije
iscrpan niti pun benchmark; svi dani jednog požara ostaju u istoj particiji.
[Screen izvještaj](../reports/real-fire-data/cfsds-cohort-screen.json),
[kohort manifest](../data/manifests/cfsds-v1_1-pilot-cohort.json).

**Prvi simulator slučaj `2018_747`, target 16.08.2018:** napravljena je 20×20 × 100 m
karta s Canadian FBP 2014b gorivima, MRDEM 30 m terenom, ERA5-Seamless satnim vremenom,
prethodnim požarnim stanjem i zasebnim targetom za naredni dan. Sve ćelije u scar/front
/target su na podržanom C-3 ili D-1 gorivu. C++ je prihvatio 175 ranije opožarenih i
31 aktivnu ćeliju. Šest no-action seedova (123–128; bez treniranja/intervencija) završilo
je uspješno. Svih šest dalo je istu mapu od 66 ha prema CFSDS cilju 15.39 ha (IoU 0.2187),
a novo širenje dodirnulo je 19 rubnih ćelija našeg 2×2 km isječka. Trajanje runova se
razlikovalo. Dakle konverzija radi, ali
ovaj replay pokazuje veliko neslaganje i rubni efekat; ne validira fiziku niti dokazuje
korist agenta. [Replay mjere](../reports/real-fire-data/2018_747-day228-replay.json),
[mapa](../reports/real-fire-data/2018_747-day228.png).

**Dodatne train provjere, bez treniranja:** `2018_241` i `2018_1770` su pretvoreni i
pokrenuti od historijskog stanja bez početnog zagrijavanja. Bez gašenja je simulator u
prvom slučaju zahvatio svih 400 ćelija: 237 ha novog gorenja prema 12.15 ha opaženih
(IoU 0.0376). U drugom je dodao 73 ha prema 12.15 ha (IoU 0.1361). `2018_241` je dao
iste mjere i kad uključimo 20 minuta zagrijavanja, pa to zagrijavanje nije glavni uzrok
neslaganja. Kandidat `2014_538` nije prošao konverziju jer dio historijskog scar/fronta
upada na vodu ili ne-gorivo u FBP 2014b karti. Ovi nalazi potvrđuju da geometrijski
odabrani kandidati još nisu provjereni slučajevi. [2018_241 mjere](../reports/real-fire-data/2018_241-day227-replay.json),
[2018_1770 mjere](../reports/real-fire-data/2018_1770-day224-replay.json),
[odbijeni `2014_538`](../reports/real-fire-data/2014_538-fuel-rejection.json).

Nakon izmjene probe opcije i C++ initial-state podrške, novi isolated Docker image je
ponovo prošao svih 12 kratkih postojećih Sub20 inference slučajeva; PPO težine su ostale
iste. Sažetak: [regression receipt](../reports/firehose-verification/real-case-image-regression.json).

CFSDS target je dnevna satelitska procjena, ne tačan satni ground-truth front; suppression
status nije spojen. FBP karta je 250 m resamplovana na 100 m, DEM 30 m, a vrijeme je
reanalysis tačka 5.2 km od centra. Dnevni FWI kodovi su ponavljani kroz 24 sata zbog
nedostatka satnih vrijednosti u CFSDS. Za heldout 2019/2022–24 još treba odgovarajuće
fuel-map vintages (2019/2024) i kvalitetni inputi. BiH/MedEU ostaje kasnija odvojena
studija jer njegovi evropski NFFL fuel kodovi nisu isti kao Canadian FBP.

Sljedeći posao: sistemski provjeriti gorivo, vrijeme, FBP parametre i veličinu domene na
train slučajevima, pa utvrditi postoji li konfiguracija Cell2Fire koja prođe no-action
gate bez podešavanja na validation/test ciljevima. Preostaje TASK-004c terminal/damage
export; multi-cell
initial-state import (TASK-017) i tri train FireCase konverzije/no-action replaya (TASK-016)
su ostvareni. Glavno treniranje je na čekanju dok no-action gate ne bude prihvatljiv
na više train slučajeva; test skup se ne koristi za kalibraciju.

## Environment reproducibility — 2026-10-30

U feature checkoutu je napravljen moderni Python 3.12.4 `.venv` s optional RL, GIS i
knowledge alatima. Geospatial stack je izolovan: rasterio 1.4.4, geopandas 1.2.0,
pyproj 3.8.0, xarray/rioxarray, netCDF4, SciPy, CDS API klijent i ostale zavisnosti;
GeoTIFF nearest-neighbour reprojection/import smoke je prošao. Kombinovani freeze je
`requirements/research-macos-arm64-py312.freeze.txt`. Prošlo je 26 aplikacijskih testova, 15 knowledge testova, strogi checker za
67 Markdown fajlova, synthetic CLI smoke i 1,024-koračni synthetic PPO
smoke. Legacy Firehose image je svježe izgrađen na Linux ARM64 iz pinovanih upstream
commitova; 12/12 inference slučajeva su prošli, sa ugašenom mrežom i bez treninga.
Tačne verzije i image/source hashovi su u [environment receipt](../reports/environment-setup/README.md).
Ovaj setup ostavlja known adapter mismatch aktivnim; environment PASS nije research-ready.

Dogrib gorivo/elevation dijele blok sa Sub20 mapom, pa nije nezavisan test prostorne
generalizacije. MedEU je zaseban mogući evropski track, ali nije potreban za glavni
Canadian FBP projekat i još nije pretvoren u simulator input.

## Ograničenja koja su stvarno potvrđena
Legacy fixed-model reset i brojač za početni Sub20 warmup i dalje imaju poznatu razliku
(206 naspram 207); eksplicitni sync reset je daje 207/207. Stvarni CFSDS pilot koristi
poseban multi-cell importer i provjerava početni C++ grid. Preostali TASK-004c treba da
izveze kumulativnu štetu i jasan terminalni razlog za online RL adapter. Simulatorov
`done` ne razlikuje containment od vremenskog horizonta; zato **research_ready=false**.

## Ostalo što radi
Baza zahtjeva/rubrike/literature/odluka, synthetic-v1 engine i pet baseline politika,
upareni eksperimenti i manifesti, 300-epizodni sintetički replay, moderni Gym/PPO smoke.
Prethodni sintetički artefakti ostaju historijski dokaz; nisu Cell2Fire rezultati.

## Dokazi
- [Runtime nalazi](research/FIREHOSE_VERIFICATION.md), [dataset](research/DATASET.md).
- `reports/firehose-verification/`: input inventar, 12 rezultata, summary, checks, environment.
- 26 testova prolazi s modernim optional environmentom; 22 core + 4 optional RL testa.
- Originalni Firehose i contrib checkouti ostaju neizmijenjeni; samo build flagovi i
  eksplicitna dijagnostika reset/seed ponašanja su dodani u naš kod.
- Docker/legacy i moderni .venv su odvojeni. Legacy inference je bez treniranja i
  plaćenog compute-a. Kod/dokumentacija su objavljeni kroz [PR #1](https://github.com/goralija/wildfire-rl-adaptation/pull/1).

Sljedeće: pilot replay review i fuel/terrain/weather/domain dijagnostika → nekoliko
train-only no-action replaya → FBP fuel vintages za heldout godine + suppression/QC
spajanje → zamrzavanje event testa → preostali TASK-004c adapter → upareni benchmark /
treniranje samo nakon prolaza replay gatea.
Nema provjere fizike simulatora na BiH podacima, potvrde RL prednosti ili generalizacije.
Deadline/compute i licence za sirove podatke ostaju otvoreni.

## Pregled i odgođena sitnica
I bootstrap i novi runtime pregled su prošli bez kritičnih ili važnih nalaza.
Novi pregled nezavisno potvrđuje testove, evidence/provenance i dataset hashove.
Jedan stari minor ostaje TASK-010:
JSON null config u synthetic CLI-u daje traceback umjesto uredne poruke.

## Handoff za kolegu
[HANDOFF](../HANDOFF.md) sadrži prenosiv clone/setup, put do legacy runtimea,
pribavljanje lokalnih podataka i trenutno stanje replaya.
Za objavu ponovo prolazi svih 26 testova u modernom environmentu. Čisti lokalni
Git klon s novim venvom i bez dodatnih paketa prolazi 22 testa (4 optional preskočena)
i synthetic smoke; originalni lokalni setup nije preduslov za taj početak.
Korisnik je odobrio objavu cijele feature grane i PR prema početnom mainu; ADR-008.
