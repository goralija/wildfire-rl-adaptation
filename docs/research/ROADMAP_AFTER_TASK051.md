---
type: Playbook
title: "Plan rada poslije TASK-051: faze s uslovima prelaska (dogovor tima 2026-12-12, ADR-078)"
description: "Dogovoreni redoslijed: hibrid A (bez treninga), dotrening B, sinteza, stvarni TRAIN požari, VALIDATION jednom, TEST 2024 na kraju. Svaka faza ima uslov koji mora biti ispunjen prije sljedeće; novi sintetički test skupovi imaju 187 požara."
status: historical
sources:
  - resource: /docs/specs/DECISION_RECORDS.md
  - resource: /docs/research/TASK_051_HISTORY.md
  - resource: /docs/research/TASK_051_LOSS_ANALYSIS.md
  - resource: /docs/research/TASK_051_DIAGNOSIS.md
  - resource: /reports/synthetic/task-051-budget-learning-v1.json
---
# Plan rada poslije TASK-051

**Svih šest faza je završeno.** Ovaj plan čuva ranije uslove prelaska.
Skup T3, prvobitno predviđen kao rezerva, iskorišten je za provjeru zaštite zone (TASK-007).
[Dnevnik eksperimenata](EXPERIMENT_LOG.md) povezuje planove s rezultatima.

Dogovor tima je od 2026-12-12 ([ADR-078](../specs/DECISION_RECORDS.md)), a polazište je
[historija TASK-051](TASK_051_HISTORY.md).

## Pravila koja važe za sve faze

1. **Uslov prelaska (gate).** Faza se ne preskače i ne počinje dok prethodna ne ispuni svoj uslov.
   Ako uslov ne prođe, zapisuje se rezultat i odlučuje se po tački „Ako ne prođe“, umjesto da se
   ide dalje s nečim što ne valja.
2. **Plan prije mjerenja.** Svaka faza s mjerenjem ima ADR i zamrznuti config prije pokretanja:
   šta se mjeri, na kojim podacima, kojom mjerom i s kojim pragom.
3. **Novi sintetički test skup ima 187 požara** (odluka tima). To je prvih 187 požara koji prođu
   isti filter kao do sada (no-op rast ≥ 500 ćelija), iz novog, nikad korištenog opsega seedova,
   sa 2 varijante širenja po požaru i novom solju.
   - **T2** (za faze 2a i 2b): seedovi od **76000** naviše, sol `TASK057-test2`.
   - **T3** (rezerva, ako se plan faze 2b promijeni poslije rezultata 2a): seedovi od **77000**
     naviše, sol `TASK057-test3`.
   - Prije gradnje T2 u `budget_learning.USED_SEED_RANGES` (ili u novom modulu) treba upisati sve
     opsege fire seedova koje je TASK-051 već koristio, da ih kod odbije:
     - 72000–72199 (trening), 72990–72992 (pilot), 73000–73099 (stari test);
     - 74000–74001 (jedinični testovi, mapa 64×64, sol `TASK051-test`).
   - Opseg 74000–75999 se ne koristi za test skupove.
   - U prvom testu (73000–73099) ocijenjeno je 56 od 65 početnih požara. Taj skup se više ne koristi.
4. **Svaki test skup se gleda jednom po unaprijed zapisanom planu.** Rezultat se prijavljuje
   kakav god bude, uz sve ranije rezultate.
5. **Stvarni podaci:** TRAIN (FEDS 2018–2019) se smije koristiti slobodno; VALIDATION samo
   jednom, po planu; TEST 2024 tek na samom kraju.
6. **Dugi runovi** idu iz korisnikovog terminala (Claude Code gasi pozadinske procese pri malo
   RAM-a), s najviše 3 radnika i s checkpointima.
7. **Git:** novi rad ide u grane složene na postojeće: #30 → #31 → #32 → #33 → …. Nikad squash;
   merge radi Harun. *Dopuna 2026-12-14:* uz Harunovu dozvolu lanac #30 → #34 je spojen u `main`
   (merge commit, redom); novi rad (TASK-007, faza 4) ide u nove grane iz `main`.

## Faza 0 — dokumentacija i plan (završeno 2026-12-12)

- **Urađeno:** [historija](TASK_051_HISTORY.md), [analiza gubitaka](TASK_051_LOSS_ANALYSIS.md),
  ovaj plan, ADR-078, ažurirani STATUS, NEXT_SESSION i BACKLOG.
- **Uslov prelaska:** ispunjen.

## Faza 1 — preregistracija A i B i novi test skup T2 (~2–3 h rada, bez dugog računanja)

**Stanje (2026-12-12): završeno.** ADR-079 i config `task-057-hybrid-v1.json` (`c178fe9e…`) su
commitani prije gradnje T2. T2 ima 187 požara i 328 slučajeva (seedovi 76000–76325,
[manifest](../../reports/synthetic/task-057-t2-manifest.json)). Primarni testovi su A i B −
`downwind` na B=2 i B=4 (Holm preko 4), a primarna mjera je prosjek; medijan, broj pobjeda i sign
test se uvijek prijavljuju. Checkpoint za B je svakih 2.560 odluka, jer 10.240 > 10.000.

**Cilj:** prije ijednog mjerenja zapisati plan za opciju A i opciju B zajedno, i napraviti T2.

**Šta se radi:**
1. ADR-079 (preregistracija) sadrži:
   - **Hibrid A:** u 0 h prvu jedinicu šalje `downwind`. Od 12 h nadalje odlučuje postojeći v3
     osnovni agent (`run-3/checkpoints/seed*-base.zip`, 10 seedova); budžet koji ostane troši
     agent. Bez treninga. Obrazloženje: ADR-074 (prva odluka nema naučivu prednost) i analiza
     gubitaka (agent u 75% slučajeva mijenja prvu odluku i tu gubi).
     - Na **B=1** hibrid je identičan `downwind`: jedina jedinica ide u 0 h. Zato je B=1 samo
       kontrola ispravnosti (razlika mora biti 0), a ne test. Primarno su B=2 i B=4.
     - Agent u 12 h vidi stvarno stanje poslije `downwind` prve jedinice, a ne stanje na koje je
       treniran. To je razlog za opciju B.
   - **B:** isti hibrid, ali se postojeći v3 osnovni modeli dodatno treniraju samo na trening
     požarima (72000–72199). Prvu odluku uvijek donosi `downwind`, a gradijent ide samo kroz
     odluke od 12 h. Dužina i postavke se zapisuju unaprijed; prijedlog je 10.000 odluka po
     seedu, K1e, checkpoint svakih 10.240 odluka.
     - Prijedlog izvedbe: wrapper oko `DispatchLineEnv` čiji `reset()` interno odigra `downwind`
       u 0 h i vrati opažanje u 12 h. PPO tada vidi samo odluke 1–3, uz isto opažanje (82
       vrijednosti) i iste maske.
     - Nastavak treninga s učitanog modela ide preko `budget_learning.train(..., model=...)`, koji
       seeda okruženje poslije `set_env`, ili `train_chunked` uz checkpointe.
     - Trening B se radi na B=2. Kao i kod osnove, budžet je u opažanju.
   - **Primarna poređenja:** A − `downwind` i B − `downwind` na B=2. Sekundarno: B=1 i B=4, te
     B − A.
   - **Mjera, odlučiti unaprijed:** prijedlog je prosjek kao primarna mjera, kao do sada; medijan
     i broj pobjeda po požarima kao druga primarna mjera s Holm korekcijom, ili samo opisno. Ovo se
     odlučuje u ADR-079 prije podataka, ne poslije.
   - **Statistika:** upareni sign-flip po požarima, Holm preko svih primarnih testova,
     dvonivojski bootstrap; prag p < 0,05 (Holm), prosjek ≥ 1 pp i donja granica > 0. Sigurnost
     se gleda kao C3 (neinferiornost).
2. **Kod (testovi prije koda):**
   - akter hibrida (prva odluka `downwind`, ostale model);
   - za B: trening u kojem prvu odluku donosi pravilo (wrapper okruženja ili maska);
   - generator T2 („prvih 187 prihvaćenih od seeda X“, deterministički, s provjerom da su seedovi
     neiskorišteni);
   - runner za ocjenu na T2.
3. Zamrznuti config `configs/frozen/task-057-hybrid-v1.json`.

- **Uslov prelaska:** ADR-079 i config su commitani prije bilo kakve ocjene; testovi prolaze; T2
  je izgrađen i ima tačno 187 požara (broj i hashovi zapisani); nijedna politika još nije
  pokrenuta na T2.

## Faza 2a — opcija A na T2 (~2–3 h računanja, bez treninga)

**Stanje (2026-12-13): završeno** (dopuna ADR-079, 3,6 h). A − `downwind`: +0,89 pp na B=2
[−0,09; +1,83] i +0,60 pp na B=4. Prag nije prođen, ali je A opisno bolji na 108 i 117 od 187
požara. Provjera B=1 prolazi, a sigurnost je neinferiorna. B se radi po planu, bez promjene.

- **Šta:** hibrid A (10 seedova) i 9 pravila na T2, na B=1, 2 i 4.
- **Ishod:** izvještaj `reports/synthetic/task-057-hybrid-A-v1.json` i dopuna ADR-079 s rezultatom.
- **Uslov prelaska na 2b:** A je izvedena i zapisana točno po planu, bez obzira na rezultat. B se
  radi u svakom slučaju, jer je unaprijed planirana.
- **Ako je A jasno lošija od `downwind`:** B se i dalje izvodi po planu, ali se u izvještaju
  navodi da hibrid bez treninga ne pomaže.
- **Ako poslije A želimo promijeniti B:** novi ADR i test na T3, ne na T2.

## Faza 2b — opcija B: dotrening i ocjena na T2 (~7–8 h)

**Stanje (2026-12-13): završeno** (ADR-080, 8,5 h). B − `downwind`: +0,64 pp (B=2) i +0,19 pp (B=4).
Konačni Holm preko 4: nijedan test ne prolazi. B − A je negativno. Opisno su A i B bolji od
`downwind` na 57–63% požara. Uslov za fazu 4 (prolaz praga) nije ispunjen; potrebna je odluka tima.

- **Šta:** dotrening 10 v3 modela na trening požarima (samo odluke od 12 h), pa ocjena na T2.
- **Ishod:** izvještaj `reports/synthetic/task-057-hybrid-B-v1.json` i ADR s rezultatom (ADR-080).
- **Uslov prelaska na fazu 3:** A i B su zapisani. Faza 3 ide uvijek, jer se rezultati pišu
  kakvi god jesu.

## Faza 3 — sinteza: izvještaj, grafikoni, poster (TASK-009, ~4–6 h)

**Stanje (2026-12-13): izvještaj, grafikoni i poster su gotovi**
([izvještaj](FINAL_REPORT_SYNTHETIC.md); 6 SVG grafikona, tabela brojeva i poster u HTML i PDF u
`reports/figures/`). **Uslov za fazu 4 nije ispunjen automatski:** A/B nisu prošli prag, pa faza 4
traži izričitu odluku tima s razlogom.

- **Šta:** cijela priča (TASK-051 i faza 2), svi pokušaji i ograde.
- **Izvještaj sadrži:**
  - pitanje i simulator;
  - metodu: preregistracija, podjela trening / validacija / test, statistika;
  - put v1 → v3, dijagnozu i provjeru signala;
  - test ADR-077 i analizu gubitaka;
  - rezultate A i B na T2;
  - šta to znači, ograde (simulator, buldožeri) i sljedeći koraci.
- **Grafikoni:** put v1 → v3, C1 po budžetu, fine-tuning, provjera signala, analiza gubitaka i
  rezultati A/B.
- **Ishod:** `docs/research/FINAL_REPORT_SYNTHETIC.md`, slike u `reports/figures/`, poster.
- **Uslov prelaska na fazu 4:** izvještaj je napisan, **i** postoji razlog za stvarne podatke:
  - ili A/B pokazuje prednost nad `downwind` na T2 (prolazi prag iz ADR-079);
  - ili tim izričito odluči da stvarne TRAIN požare treba probati iz drugog razloga (npr. rad,
    profesor), uz zapis tog razloga.

  Ako nijedno ne važi, projekat se zaključuje sintetičkim nalazom.

## Faza 4 — stvarni TRAIN požari (TASK-052, razvoj, ~1–2 dana)

- **Šta:**
  - adapter FEDS → `LineCase` (ulazi za TRAIN 2018–2019 su već preuzeti, TASK-056 preflight);
  - pokretanje izabrane politike (hibrid ili agent) i pravila na stvarnim TRAIN požarima. To je
    dozvoljeno više puta.
- **Ishod:** razvojni izvještaj i ADR.
- **Uslov prelaska na fazu 5:** na stvarnim TRAIN požarima politika radi tehnički ispravno i
  pokazuje rezultat koji opravdava trošenje VALIDATION skupa. Ako ga ne pokazuje, ne ide se
  dalje; nalaz se zapisuje.

## Faza 5 — VALIDATION (stvarni), jednom

- **Šta:** preregistracija pa jedno pokretanje na stvarnom VALIDATION skupu.
- **Uslov prelaska na fazu 6:** rezultat je zapisan; tim odlučuje da li ide na konačni test.

## Faza 6 — TEST 2024 (stvarni), na kraju projekta, jednom

- **Šta:** konačna tvrdnja. Zaključan do tada.

## Dopuna 2026-12-14 — šta važi za faze 4–6 i gdje je TASK-007

- **Na stvarnim podacima se ne trenira.** Pokreće se gotova politika (hibrid A) i `downwind`;
  TRAIN smije više puta, VALIDATION i TEST po jednom, po preregistraciji.
- **Prioritetni gubici** (stvarne urbane ćelije, gorivo 91) mogu ući u istu preregistraciju kao
  sekundarna, opisna mjera. To ne troši dodatni pogled na VALIDATION ili TEST.
- **VALIDATION (20 požara) je već korišten jednom u SimFire studiji (ADR-031/032).** Za novu
  politiku je to novi preregistrovani pogled, ali se to navodi u izvještaju.
- **Računanje ide jedno po jedno** (RAM, najviše 3 radnika); preklapa se samo pisanje koda i
  dokumentacije.

### Zasebna grana — TASK-007 (RQ-002 / H2, prioritetna područja)

*2026-12-15: urađeno (ADR-081 plan, ADR-082 rezultat: H2 podržana u simulatoru). Tekst ispod je
historija odluke.*

Plan ADR-078 pokriva samo RQ-001. Drugo pitanje iz [protokola](PROTOCOL.md) nije u fazama 1–6 i
zasebno čeka odluku tima. Ne zavisi od faza 4–6 i ne mijenja njihove rezultate. Opcije, razlozi
zašto nije rađeno i koraci su u [preostalom poslu](PROJECT_REMAINING_WORK.md):
- mali preregistrovani eksperiment na sintetici (zona na putu požara, ponderisana nagrada,
  ocjena na T3; ~1 dan rada + računanje preko noći), ili
- ADR koji zapisuje da RQ-002 nije adresirano, s razlozima.

## Praktične napomene za izvođenje

- **Okruženja:**
  - `.local/rl-venv` (Python 3.11, torch, sb3_contrib) za trening, ocjenu i RL testove;
  - `.venv` za `scripts/validate_knowledge.py --strict` (treba `yaml`).
- **Testovi:**
  - `PYTHONPATH=src .local/rl-venv/Scripts/python.exe -m unittest discover -s tests -p "test_X.py"`;
  - svaki novi test koji traži torch mora ići u `tests/ci_expected_skips.txt`, inače CI `numeric`
    pada.
- **Memorija** (16 GB RAM): uzorci se učitavaju po dijelovima uz `bl.slim_cases`, keš širenja se
  oslobađa (`release_caches` / `make_env`). Za 187 požara × 2 varijante računati ~2–2,5 GB po
  radniku.
- **Dugi runovi:** iz korisnikovog terminala, s apsolutnim putanjama (worktree nema svoj
  `.local/`). Ispis ide u log, a nadzor se radi rijetko (npr. svakih 1,5 h).
- **Postojeći v3 modeli:** `.local/task-051/run-3/checkpoints/`, sa sha256 u
  `.local/task-051/run-3/jobs/*.json`. Kopija je u
  `.local/backups/task-051-v3-full-run-models/`. Učitavanje: `budget_learning.load_model(path,
  sha256)`.
- **Uzorci trening požara** su već izgrađeni: `.local/task-051/run-3/sample-train.pkl`. Ne grade se
  ponovo.

## Gdje su detalji

- **Odluke:** [DECISION_RECORDS](../specs/DECISION_RECORDS.md) (ADR-072 do ADR-078, kasnije
  ADR-079 i dalje).
- **Historija:** [TASK_051_HISTORY](TASK_051_HISTORY.md).
- **Zašto hibrid:** [TASK_051_LOSS_ANALYSIS](TASK_051_LOSS_ANALYSIS.md) i
  [TASK_051_DIAGNOSIS](TASK_051_DIAGNOSIS.md).
- **Postojeći modeli i komande:** [TASK_051_PLAN](TASK_051_PLAN.md) i
  [TASK_051_RESTORE_V2](TASK_051_RESTORE_V2.md).
- **Kod:**
  - `src/wildfire_rl/budget_learning.py`, `src/wildfire_rl/dispatch_control.py`,
    `src/wildfire_rl/signal_check.py`;
  - `scripts/run_task051_budget_learning.py`, `scripts/task051_learncheck.py`,
    `scripts/task051_eval_actions.py`.
