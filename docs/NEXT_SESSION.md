---
type: Handoff
title: "Naredni korak — faza 6: TEST 2024 po ADR-085 (2026-12-17)"
---
# Naredni korak

## 2026-12-17 (završno) — izvještaj i poster gotovi; ostaje merge (Harun)

Urađeno: `docs/research/FINAL_REPORT.md`, `reports/figures/final-poster.html|pdf`, grafikoni task052-fig0/7–10.
Ostaje po želji korisnika: Google doc, backup `.local`, PR #36 iz drafta u review; merge samo uz Harunov OK.

## 2026-12-17 (kraj) — svih 6 faza završeno; sljedeće izvještaj i merge (Harun)

TEST 2024 je ocijenjen jednom (ADR-085 dopune, `not_worse`, A +0,40 pp na B=2). Ostaje: odjeljak
„Stvarni požari" u završnom izvještaju (TRAIN/VALIDATION/TEST tabela, poređenje sa SimFire studijom,
zašto LF2023), poster, Google doc, backup `.local`, PR #36 iz drafta → review; merge samo uz Harunov OK.

## 2026-12-17 (kasnije) — kohorta TEST 2024: 40 požara; sljedeće mapa, LANDFIRE LF2023, gridMET 2024

Korisnikov terminal (`.venv`, iste varijable `$env:PYTHONPATH`, `$py`, `$plan` kao ispod): (1)
`build_feds_simfire_inputs.py --preflight --manifest data\manifests\feds-episode-cohort-test2024-v1.json
--test-plan $plan`; (2) isto s `--fetch-split test --out-dir <R>\.local\feds-simfire-cases-test2024`;
(3) `fetch_gridmet_archives.py --year 2024 --out-dir <R>\.local\gridmet --test-plan $plan`; (4)
`sample_gridmet_episode_weather.py --split test --test-plan $plan --manifest … --preflight
reports\real-fire-data\feds-simfire-grid-preflight-test2024-v1.json --out
<R>\.local\gridmet\feds-episode-weather-test2024-v1.json --coverage-report
reports\real-fire-data\feds-gridmet-weather-test2024-coverage-v1.json`. Zatim `prepare` i jedan `run`.

## 2026-12-17 (večer) — ADR-085 prihvaćen; kapija ponovljivosti 2023, pa podaci za 2024

Plan i config su zamrznuti (sha256 `843e73ec…`), brava i graditelj kohorte su commitani. Redoslijed
(ADR-085, „Koraci"): (1) kapija ponovljivosti na 2023 (`build_test2024_cohort.py replicate`, čita samo
2023); **samo ako prođe**: (2) FEDS 2024 obod i front (`fetch_feds_archive.py --test-plan …`, MD5),
(3) kohorta 2024 (`build_test2024_cohort.py build --test-plan …`) → dopuna ADR-085 (broj požara,
sha256 manifesta), (4) mapa (`build_feds_simfire_inputs.py --preflight`), LANDFIRE LF2023 + LF2020
(`--fetch-split test`), gridMET 2024 i uzorkovanje vremena (`--split test`), (5) `prepare` → dopuna,
(6) `run` **jednom** → dopuna s presudom. Svaki TEST korak traži `--test-plan
configs/frozen/task-052-real-test-v1.json`. U izvještajima uvijek navesti zašto LF2023 (curenje).

Kapija ponovljivosti je **prošla** (dopuna ADR-085, `b8e204a`). Sljedeće iz korisnikovog terminala
(`.venv`), pa stop dok se broj požara i sha256 manifesta ne upišu u dopunu ADR-085:

```powershell
cd "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.worktrees\task-051-budget-learning"
$env:PYTHONPATH = "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.worktrees\task-051-budget-learning\src"
$py = "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.venv\Scripts\python.exe"
$plan = "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.worktrees\task-051-budget-learning\configs\frozen\task-052-real-test-v1.json"
& $py scripts\fetch_feds_archive.py --year 2024 --layer perimeter --test-plan $plan
& $py scripts\fetch_feds_archive.py --year 2024 --layer fireline --test-plan $plan
& $py scripts\build_test2024_cohort.py build --test-plan $plan
```

## 2026-12-17 (kasnije) — VALIDATION gotov (`not_worse`); sljedeće ADR-085 (TEST 2024)

Rezultat je u dopunama ADR-084. Faza 6 traži, uz odluku korisnika: ADR-085 (pitanje, granica, pravilo
za mali uzorak prije podataka), TEST kohortu 2024 istim pravilima kao TRAIN/VALIDATION
(`build_feds_episode_manifest.py`), FEDS 2024 slojeve, gorivo prije događaja (LF2023, dostupno na
servisu), gridMET 2024, te otvaranje TEST-a u kodu samo za ADR-085 (danas ga svi alati odbijaju).

## 2026-12-17 — ADR-084 prihvaćen; korisnik preuzima VALIDATION ulaze

ADR-084 je prihvaćen (neinferiornost, granica 2 pp, pa „bolji" samo ako test to opravda; test od 5
požara), config `task-052-real-validation-v1.json` zamrznut (sha256 `9698725d…`), kod i 13 novih testova
gotovi. Preuzimanje iz korisnikovog terminala (`data-venv`, ~20–60 min), komanda po komanda:

```powershell
cd "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.worktrees\task-051-budget-learning"
$env:PYTHONPATH = "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.worktrees\task-051-budget-learning\src"
# 1) FEDS 2023 slojevi (obod + front), provjereni MD5
& "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\data-venv\Scripts\python.exe" scripts\fetch_feds_archive.py --year 2023 --layer perimeter
& "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\data-venv\Scripts\python.exe" scripts\fetch_feds_archive.py --year 2023 --layer fireline
# 2) LANDFIRE gorivo i teren + FEDS početne maske za 20 VALIDATION požara
& "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\data-venv\Scripts\python.exe" scripts\build_feds_simfire_inputs.py --fetch-split validation --out-dir "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\feds-simfire-cases"
# 3) gridMET 2023 (th, vs, fm100), provjerene arhive
& "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\data-venv\Scripts\python.exe" scripts\fetch_gridmet_archives.py --year 2023 --out-dir "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\gridmet"
# 4) vrijeme za 20 VALIDATION požara
& "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\data-venv\Scripts\python.exe" scripts\sample_gridmet_episode_weather.py --split validation --gridmet-dir "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\gridmet" --out "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\gridmet\feds-episode-weather-validation-v1.json" --coverage-report "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\gridmet\feds-gridmet-weather-coverage-validation.json"
```

Korak 2 prepisuje `reports/real-fire-data/feds-simfire-input-validation-coverage-v1.json`; to je
očekivano (referenca je zamrznuta kopija u `configs/frozen/`), agent ga vraća. Poslije preuzimanja:
`prepare` (`.venv`), dopuna ADR-084 (sha256 vremena, poklapanje ulaza, broj požara), pa **jedna**
ocjena (`rl-venv`). Tačne komande daje agent poslije provjere ulaza.

## 2026-12-16 — faza 4 gotova, kapija D6 prolazi; sljedeće ADR-084 (VALIDATION)

Rezultat je u dopuni ADR-083 i `reports/synthetic/task-052-real-train-v1.json`. Sljedeće, uz odluku
korisnika: ADR-084 (preregistracija VALIDATION 2023: iste politike, mjere i statistika; prag i test
prije podataka), zatim preuzimanje VALIDATION ulaza (20 požara, LANDFIRE, FEDS maske, gridMET 2023),
`prepare` i **jedno** pokretanje. TEST 2024 ostaje zatvoren.

## 2026-12-15 (večer) — ADR-083 prihvaćen, kod i testovi gotovi; korisnik pokreće fazu 4

Korisnik je prihvatio D1–D7. ADR-083 je prihvaćen, config zamrznut (sha256 `527968ab…`), 26 testova
napisano prije koda i prolaze; kod: `src/wildfire_rl/real_cases.py`, `scripts/run_task052_real_train.py`.
Koraci iz korisnikovog terminala, jedan po jedan (PowerShell):

```powershell
# 0) kopija ulaza (jednom): FEDS rasteri i maske + gridMET TRAIN vrijeme u glavni .local
Copy-Item -Recurse "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.worktrees\task-056-ca-vs-simfire\.local\feds-simfire-cases" "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\feds-simfire-cases"
New-Item -ItemType Directory -Force "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\gridmet"
Copy-Item "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.worktrees\task-056-ca-vs-simfire\.local\gridmet\feds-episode-weather-train-v1.json" "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\gridmet\"
cd "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.worktrees\task-051-budget-learning"
# 1) priprema u .venv (rasterio, pyproj): 98 požara, 2 varijante, no-op vatre, filter, urbana zona (~10-20 min)
& "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.venv\Scripts\python.exe" scripts\run_task052_real_train.py prepare --config configs\frozen\task-052-real-train-v1.json --out "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\task-052\run-1" --local-root "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation" *> "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\task-052-prepare.log"
# 2) ocjena u rl-venv, bez treninga, 3 radnika (~2-4 h) -> reports/synthetic/task-052-real-train-v1.json
& "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\rl-venv\Scripts\python.exe" scripts\run_task052_real_train.py run --config configs\frozen\task-052-real-train-v1.json --out "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\task-052\run-1" --local-root "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation" --workers 3 *> "C:\Users\Korisnik\Desktop\wildfire-rl-adaptation\.local\task-052-run.log"
```

Poslije koraka 1: commit `reports/synthetic/task-052-real-train-manifest.json`. Ako ispiše `STOP`
(manje od 20 požara prolazi filter), ništa dalje ne pokrećemo: odluka ide u dopunu ADR-083. Prekinut
korak 2 se nastavlja istom komandom. Poslije koraka 2: dopuna ADR-083 (rezultat i kapija D6),
razvojni izvještaj, pa ADR-084 (VALIDATION).

## 2026-12-15 (kasnije) — završna faza pripremljena; prvo odluke D1–D7

Sve je u [programu završne faze](research/FINAL_PHASE_PLAN.md) i ADR-083 (prijedlog), grana
`f/task-052-real-fires`. Redoslijed:
1. Korisnik bira D1–D7 (razlog, politike, vjetar 0,10, filter 500, 2 varijante, kapija za VALIDATION).
2. Agent: ADR-083 prihvaćen + zamrznuti config → testovi → `real_cases.py` i
   `scripts/run_task052_real_train.py`.
3. Korisnik: kopija ulaza iz `.worktrees/task-056-ca-vs-simfire/.local/` u glavni `.local`, zatim
   `prepare` (`.venv`) i `run` (`rl-venv`, ~1–2 h). Tačne komande dolaze s kodom.
4. Razvojni izvještaj, kapija D6, pa faza 5 (VALIDATION jednom) i faza 6 (TEST 2024).

## 2026-12-15 — TASK-007 završen; sljedeća je faza 4 (stvarni TRAIN, TASK-052)

TASK-007 je gotov (ADR-082: H2 podržana u simulatoru; PR #35 čeka Harunov merge). Po dogovoru tima
sada ide faza 4, nova grana iz `main` (ili složena na `f/task-007-priority` dok #35 nije spojen):
1. **ADR-083:** razlog tima za fazu 4 (prag ADR-079 nije prođen; npr. uslov 2 definicije završetka i
   pitanje profesora), politika (hibrid A i `downwind`), mjere (spašeni udio; gubitak stvarnog
   urbanog goriva 91 samo opisno), šta opravdava VALIDATION.
2. **Testovi pa adapter** `EpisodeSpec` → `LineCase` (`synthetic_real_cases.py`; cijeli raster 256×256
   kao trening v3, D7; provjera 82 obilježja), filter ≥ 500 ćelija.
3. Pokretanje na 98 TRAIN požara iz korisnikovog terminala (~1–2 h, bez treninga), razvojni izvještaj.
4. VALIDATION (jednom, preregistrovano) i TEST 2024 (na kraju) po [planu](research/ROADMAP_AFTER_TASK051.md).

## 2026-12-15 — TASK-007: T3 i dotrening gotovi (koraci 1 i 2); sljedeća je ocjena (korak 3)

ADR-081 je prihvaćen i zamrznut (config sha256 `7cfb855a…`), kod i 21 test su na PR #35. Tri
koraka iz korisnikovog terminala, jedan po jedan (najviše 3 radnika), iz worktreea
`.worktrees/task-051-budget-learning` (grana `f/task-007-priority`); `<R>` je glavni klon:

```powershell
# 1) T3 sa zonama + zone TRAIN uzorka (~45 min); poslije: commit manifesta
<R>\.local\rl-venv\Scripts\python.exe scripts\run_task007_priority.py build --config configs\frozen\task-007-priority-v1.json --out <R>\.local\task-007\run-1 --local-root <R> --workers 3
# 2) dotrening P i K, 10 seedova (~13–14 h)
<R>\.local\rl-venv\Scripts\python.exe scripts\run_task007_priority.py run --phase train --config configs\frozen\task-007-priority-v1.json --out <R>\.local\task-007\run-1 --local-root <R> --workers 3
# 3) ocjena na T3 (~3–4 h) -> reports/synthetic/task-007-priority-v1.json
<R>\.local\rl-venv\Scripts\python.exe scripts\run_task007_priority.py run --phase eval --config configs\frozen\task-007-priority-v1.json --out <R>\.local\task-007\run-1 --local-root <R> --workers 3
```

Prekinut korak se nastavlja istom komandom. Poslije koraka 3: ADR-082 (Holm preko 2, cijena,
sekundarno), izvještaj i poster; zatim faza 4 (stvarni TRAIN).

## 2026-12-14 — poslije mergea #30 → #34: dvije odluke tima

Sintetički dio je u `main` (izvještaj, grafikoni, poster, ADR-071–080). Prije novog rada tim
odlučuje, a svaka odluka ide u novi ADR i novu granu iz `main`:
1. **Faza 4 (TASK-052, stvarni TRAIN) da ili ne, s razlogom.** Ako da: ADR, adapter
   `EpisodeSpec` → `LineCase` (cijeli raster 256×256 kao trening v3, D7), filter ≥ 500 ćelija,
   pokretanje hibrida A i `downwind` na 98 TRAIN požara (~1–2 h računanja, bez treninga). Zatim
   faze 5 i 6 po [planu](research/ROADMAP_AFTER_TASK051.md).
2. **TASK-007 (RQ-002 / H2):** preregistrovani eksperiment na T3 (seedovi od 77000) ili ADR
   „nije adresirano“. Koraci i procjene: [preostali posao](research/PROJECT_REMAINING_WORK.md).
3. Poslije odluka: Google dokument, backup `.local/`, priprema odbrane.

## 2026-12-13 (kasnije) — odluka tima o fazi 4

Faza 3 je gotova ([izvještaj](research/FINAL_REPORT_SYNTHETIC.md), grafikoni i poster u
`reports/figures/`). Prije bilo čega dalje tim odlučuje:
1. **Faza 4 (stvarni FEDS TRAIN, TASK-052) da ili ne.** Ako da: zapisati razlog u novi ADR, jer
   prag ADR-079 nije prođen. Zatim preregistracija adaptera FEDS → `LineCase` i politike (hibrid A
   ili `downwind`).
2. **Ako ne:** projekat se zaključuje sintetičkim nalazom; merge lanca #30 → #34 radi Harun.
3. Ostale ideje (učenik s tablicama akcija za drugu odluku, bogatije opažanje) traže novi plan i
   T3.

## 2026-12-13 — faza 3: sinteza (TASK-009), zatim odluka tima o fazi 4

Faze 2a i 2b su završene (ADR-079 dopuna, ADR-080): A i B nisu prošli prag, a opisno su iznad
`downwind` na većini požara.
1. `docs/research/FINAL_REPORT_SYNTHETIC.md`, grafikoni u `reports/figures/` i poster: svi pokušaji
   (ADR-072–080), rezultati i ograde.
2. Zatim stati i pitati tim: postoji li razlog za fazu 4 (stvarni TRAIN požari)? Po ADR-078 to
   traži izričitu odluku s razlogom, jer A/B nisu prošli prag.

## 2026-12-13 — faza 2b: dotrening B i ocjena na T2 (ADR-079)

Faza 2a je završena: A je +0,89 pp na B=2 i +0,60 pp na B=4, prag nije prođen, a opisno je A
bolji na većini požara (dopuna ADR-079). Iz korisnikovog terminala, iz worktreea
`.worktrees/task-051-budget-learning` (grana `f/task-057-hybrid`, PR #34), ~8–10 h:

```powershell
<R>\.local\rl-venv\Scripts\python.exe scripts\run_task057_hybrid.py run --phase B --config configs\frozen\task-057-hybrid-v1.json --out <R>\.local\task-057\run-1 --local-root <R> --workers 3
```

**Poslije runa:**
1. Pročitati `reports/synthetic/task-057-hybrid-B-v1.json`. Prvo provjera B=1
   (`budget_one_check.B.ok`).
2. Zapisati ADR-080: konačni Holm preko 4 testa za A i B, sigurnost i sve opisne mjere.
3. Zatim faza 3 (sinteza, TASK-009).

## 2026-12-12 (veče) — faza 2a: hibrid A na T2 (ADR-079)

Faza 1 je završena (ADR-079 i dopuna, T2 izgrađen). Iz korisnikovog terminala, iz worktreea
`.worktrees/task-051-budget-learning` (grana `f/task-057-hybrid`), ~3,5–4,7 h:

```powershell
<R>\.local\rl-venv\Scripts\python.exe scripts\run_task057_hybrid.py run --phase A --config configs\frozen\task-057-hybrid-v1.json --out <R>\.local\task-057\run-1 --local-root <R> --workers 3
```

`<R>` je glavni klon. Prekinut run se nastavlja istom komandom (svaki posao se odmah upisuje).

**Poslije runa:**
1. Pročitati `reports/synthetic/task-057-hybrid-A-v1.json`. Prvo provjera B=1
   (`budget_one_check.A.ok` mora biti `true`); ako nije, stati, jer je to bug.
2. Zapisati rezultat kao dopunu ADR-079: prosjek, medijan, pobjede, sign test, 4p kao gornja
   granica Holma i sigurnost. Konačni Holm dolazi tek u ADR-080.
3. Faza 2b (dotrening B, ~8–10 h) ide u svakom slučaju, istom komandom s `--phase B`. Ako se B
   mijenja poslije rezultata A: novi ADR i T3.

## 2026-12-12 (kasnije) — sljedeće: faza 1 iz ADR-078

Pročitati, redom:
1. [ROADMAP_AFTER_TASK051](research/ROADMAP_AFTER_TASK051.md): faze i uslovi prelaska;
2. [TASK_051_HISTORY](research/TASK_051_HISTORY.md): šta je urađeno i zašto;
3. [TASK_051_LOSS_ANALYSIS](research/TASK_051_LOSS_ANALYSIS.md): zašto hibrid;
4. ADR-074, ADR-077 i ADR-078 u [DECISION_RECORDS](specs/DECISION_RECORDS.md).

**Faza 1** (bez dugog računanja):
1. Nova grana iz `f/task-057-roadmap` (npr. `f/task-057-hybrid-prereg`), PR složen na #33.
2. ADR-079: preregistracija hibrida A i dotreninga B zajedno, test skup T2 (prvih 187
   prihvaćenih od seeda **76000**, sol `TASK057-test2`; opseg 74000–75999 se ne koristi),
   mjera, statistika i pragovi. Sve se zapisuje **prije** ocjene. Na B=1 je hibrid isto što i
   `downwind` (samo provjera ispravnosti); primarno su B=2 i B=4. Detalji su u
   [planu](research/ROADMAP_AFTER_TASK051.md), faza 1 i praktične napomene.
3. Testovi prije koda, pa kod:
   - akter hibrida (`downwind` u 0 h, zatim v3 model);
   - trening B samo za odluke od 12 h;
   - generator T2;
   - runner za ocjenu.
4. Zamrznuti config `configs/frozen/task-057-hybrid-v1.json`, izgrađen T2 (broj i hashovi
   zapisani).
5. **Uslov prelaska:** sve gore je commitano, a nijedna politika nije pokrenuta na T2. Tek tada
   faza 2a (komandu korisnik pokreće iz svog terminala).

Postojeći v3 modeli su u `.local/task-051/run-3/checkpoints/` (40 zip, sha256 u `jobs/*.json`).

## 2026-12-12 — TASK-051 završen (ADR-077); sljedeće odlučuje tim

1. **Tim:**
   - pregled rezultata i zatvaranje TASK-051;
   - merge lanca #30 → #31 radi Harun; prije brisanja grane #30 bazu PR-a #31 prebaciti na
     `main`.
2. **Opcionalno, samo opisno:** zašto agent gubi na dijelu eval požara. To je analiza za
   izvještaj, ne novi test; podaci su u `.local/task-051/run-3/rows.json`.
3. **TASK-009:** sinteza, grafikoni i poster. Navesti sve pokušaje (ADR-072–077) i da rezultat
   važi za simulator s buldožerima.
4. **TASK-052 / TASK-056** (stvarni FEDS početci, CA naspram SimFire-a): nova odluka tima. Na
   sintetičkim požarima korist RL-a nije pokazana, pa je smisao TASK-052 upitan bez novog
   pitanja.
5. **Čišćenje:**
   - lokalni worktreeji i `.local/task-051/` (run-1, run-2 i tune-1 su veliki, ~13 GB uzoraka);
   - backupi u `.local/backups/` ostaju.

## 2026-12-10 — puni run v3 (ADR-076)

1. **Komanda:** `run_task051_budget_learning.py --config
   configs/frozen/task-051-budget-learning-v3.json --out <R>/.local/task-051/run-3 --workers 3`, iz
   worktreea `f/task-051-budget-learning`, u korisnikovom terminalu. `base-0..2` se preskaču;
   prekid se nastavlja istom komandom.
2. **Poslije runa:**
   - izvještaj `reports/synthetic/task-051-budget-learning-v1.json` (runner ga piše);
   - ADR s rezultatom C1, C2, C2k i C3 po pravilu iz ADR-072;
   - u izvještaju navesti sve pokušaje (v1, podešavanje, v2, v3) i da rezultat važi za buldožere.
3. **Ako treba povratak:** tagovi `task051-v3-beats-downwind` (v3) i `task051-v2-downwind-level`
   (v2).

## 2026-12-09 — provjera učenja v2 (ADR-075), iz korisnikovog terminala

1. `run_task051_budget_learning.py --config configs/frozen/task-051-budget-learning-v2.json
   --out <R>/.local/task-051/run-2 --only base-0,base-1,base-2`, ~3 h.
2. `task051_learncheck.py --run <R>/.local/task-051/run-2 --cases 0:120 --fixed-cases 120:376
   --env-options '{"crew":"dozer","standoff":7,"trend_features":true}'`, ~1 h.
3. **PASS:** puni run u run-2 istom komandom bez `--only` (~25 h; oracle se ne pokreće).
   **FAIL:** stati i zapisati.

## 2026-12-08 (kasnije) — provjera učenja prije punog runa (dopuna ADR-072)

1. Kad `base-0..2` završe (~4 h), pokrenuti
   `scripts/task051_learncheck.py --run <R>/.local/task-051/run-1 --seeds 0,1,2`.
2. Ishod:
   - **PASS:** puni run istom komandom iz [plana](research/TASK_051_PLAN.md) u isti direktorij;
     preostalo je ~31 h.
   - **FAIL:** stati; ADR-073 i config v2 s postavkama za učenje od nule, pa ponovna provjera.
3. Poslije runa: izvještaj, ADR s rezultatom i PR #31. U izvještaju navesti ogradu za C2 na B=4:
   osnova na B=2 nikad nije vidjela B=4.

## 2026-12-08 — plan TASK-051 zamrznut; sljedeće je trening na korisnikov znak

1. **Trening TASK-051** (~35 h na 3 radnika, niži prioritet), komandom iz
   [plana](research/TASK_051_PLAN.md#zamrznuto-2026-12-08-adr-072). Prekinut run se nastavlja
   istom komandom.
2. **Poslije runa:**
   - izvještaj `reports/synthetic/task-051-budget-learning-v1.json`;
   - ADR s rezultatom, mehanički po pravilu iz ADR-072;
   - dokumentacija;
   - PR na `f/task-055-dispatch-platform` (#30).
3. **TASK-056:** ulazi su preuzeti. Sljedeće:
   - preregistracija poređenja;
   - kopiranje audit modula iz arhive `c4062a84`;
   - SimFire runtime (Python 3.9 i C++ Build Tools), uz odobrenje.

## 2026-12-07 — `dispatch` izabran i spojen; sljedeće je odobrenje plana TASK-051

1. **Tim odobrava [plan TASK-051](research/TASK_051_PLAN.md)** (ADR-071, predloženo). Otvoreno:
   - dužine treninga (prijedlog 20.000 + 5.000 odluka);
   - gornja granica računanja (prijedlog ≤ 30 h na 3 radnika);
   - prag neinferiornosti za bliske susrete (prijedlog 0,25 po epizodi).
2. **TASK-051, redom:** testovi → runner → timing pilot (samo vrijeme) → freeze JSON + ADR →
   trening i ocjena → ADR s rezultatom. Učenik je MaskablePPO u `.local/rl-venv`
   (`requirements/rl-windows-py311.freeze.txt`).
3. **TASK-056 (CA naspram SimFire-a), uz odobrenje:**
   - preuzimanje javnih TRAIN ulaza (~2,3 GB);
   - Python 3.9 s C++ Build Tools za SimFire, ili Harunov venv;
   - plan prije ishoda ([dokument](research/CA_VS_SIMFIRE_EVIDENCE.md)).
4. **TASK-052 (stvarni FEDS TRAIN početci na `dispatch`):** isti ulazi kao TASK-056, plus novi
   adapter FEDS → `LineCase` i vlastita preregistracija. Logično poslije TASK-051.

## 2026-12-07 — review PR-ova završen; čeka se izbor platforme, pa preregistracija TASK-051

Oba okruženja su spremna za preregistraciju i trening: `timed-line-v2` (#26) i
`dispatch-line-v2` (#28) imaju isto opažanje od 74 vrijednosti, filter malih požara i testove
spremnosti za trening ([STATUS](STATUS.md)). Sljedeći koraci, redom:
1. **Tim bira platformu** i spaja PR-ove po [HANDOFF](../HANDOFF.md) (A: #26, B: #28; za B
   novi ADR). Merge radi Harun.
   - `timed`: oko 2× jači budžetski signal u TASK-053 (R1 +12,4 naspram +6,6 pp) i ~3× brži.
   - `dispatch`: realističnija ekipa (putovanje, povlačenje, sigurnost u `info`).
   - Na uzorku faze B dvije platforme nisu razdvojive (ADR-065 dopuna 2026-12-07).
2. **Preregistracija TASK-051** prije koda i ishoda, po
   [checklisti](research/TASK_051_PREREG_CHECKLIST.md): okruženje, poređenja i kontrola,
   učenik, novi seedovi požara i soli za `spread_variant`, prag rasta na svakom ocijenjenom
   seedu, statistika s medijanom, procjena računanja iz izmjerene brzine; za `timed` model
   radnog vremena ekipe (dopuna ADR-065), a za `dispatch` tretman sigurnosti.
3. **Učenik:** MaskablePPO traži `torch` i `sb3_contrib`, kojih nema u Windows `.venv` ni u
   CI; postoji zamrznut macOS RL environment. Alternativa bez njih je numpy action-value.
4. **Otvoreno pitanje za tim:** da li TASK-051 zamjenjuje fazu 3 iz ADR-030.

## 2026-12-06 — TASK-054 (alternativa B za TASK-050): `DispatchLineEnv`

Ako je ovaj PR (#28) spojen, platforma za TASK-051 je [`DispatchLineEnv`](research/DISPATCH_CONTROL_ENV.md)
(ADR-069) i prvo treba novi ADR koji bilježi odluku tima. Sljedeće je preregistracija
TASK-051 po uslovima iz ADR-068 ispod. Efekat budžeta na ovoj platformi u TASK-053: R1 +6,6 pp, opisno.

## 2026-12-06 — TASK-053 urađen; sljedeće je izbor okruženja, pa preregistracija TASK-051

**Prije TASK-051:** tim bira jedno od dva okruženja za TASK-050 i spaja PR-ove po planu iz
[HANDOFF](../HANDOFF.md): A = `timed` (#26, zatvoriti #28); B = `dispatch` (#28, zatvoriti #26,
uz novi ADR jer mijenja izbor iz ADR-065).

ADR-068: na većim sintetičkim požarima budžet djeluje na `timed`. R1 = +12,4 pp [+5,8; +20,0],
mjereno na drugom seedu širenja ([rezultat](research/BUDGET_RESPONSE_CHECK.md)). Okruženje TASK-050 nije u ovoj
grani; dolazi s izabranim PR-om. Plan TASK-051, napisan prije koda, treba da:
- uzme uzorak s no-op rastom ≥ 500 ćelija (`budget_response.make_large_case`);
- ocjenjuje na **drugim seedovima širenja** i drugim požarima, jer se izbor za B=1 slabo prenosi
  između seedova;
- prijavi i medijan, ne samo prosjek, jer efekat nosi dio požara;
- zadrži poređenje: fine-tune na drugom B, isti učenik bez fine-tuninga, fiksne politike i
  oracle kao gornju granicu.

## 2026-12-06 — TASK-048 zatvoren; sljedeće je TASK-050

ADR-065 je izabrao `timed` za platformu studije budžeta i propisao usklađivanje vjetra, CRN
seeda i rastera ([rezultat](research/CA_PHASE_B_COMPARISON.md)). Redoslijed dalje; svaki
korak je zaseban PR, a eksperimenti traže preregistraciju:

1. **TASK-050: `timed` kao Gym okruženje.** Bez računanja, oko 1 dan.
   - `Discrete(9)`, budžet B ∈ {0, 1, 2, 4} u opažanju, isti ugovor kao `CommonControlEnv`;
   - logika iz `ca_phase_b.py` se ponovo koristi;
   - testovi prvo: CRN, budžet, gradnja ekipe, reprodukcija ishoda iz ADR-065.
2. **TASK-051: preregistrovan sintetički pilot učenja i adaptacije budžetu.** 1–2 dana,
   računanje nekoliko sati.
   - Uzorak su veći požari, jer budžet na malim požarima slabo djeluje (ADR-065).
   - Učenik se trenira na jednom B, a zatim se poredi: fine-tune na drugom B, isti učenik
     bez fine-tuninga i fiksne politike.
   - To je pitanje profesora.
   - `torch` i `sb3` nisu instalirani na Windows računaru; action-value učenik (`numpy`) radi.
3. **TASK-052: ista platforma na stvarnim FEDS TRAIN početcima.** 1–2 dana. Traži ulaze s
   Harunovog računara ili ponovnu izgradnju iz javnih izvora, kao i preregistraciju.
4. **TASK-007: prioritetna (urbana) područja na platformi.** Oko 1 dan. Prvo jedno pravilo
   za gorivo 91 (P-11), pa težinska metrika kao sekundarni ishod.
5. **TASK-009: sinteza, grafikoni i poster.** 1–2 dana.
6. **Opcionalno, odluka tima:** jedan unaprijed registrovan VALIDATION, pa TEST 2024 samo
   za zaključane politike, kao završni obračun.

### Kada je projekat završen (definicija)

Projekat je završen kad su ispunjena sva četiri uslova:
1. Na izabranoj platformi postoji preregistrovan odgovor na pitanje da li fine-tuning za
   zadani budžet pomaže u odnosu na zamrznutog agenta i heuristike. Pozitivan ili negativan
   ishod je jednako validan.
2. Odgovor je provjeren bar na stvarnim TRAIN početcima.
3. Poster i grafikoni su gotovi.
4. Repozitorij i Google dokument opisuju konačno stanje i ograničenja.

**Procjena preostalog posla:**
- **Minimum za predaju** (TASK-050, 051 i 009): oko 4–5 radnih dana. *Napomena 2026-12-06:*
  ovaj minimum ne ispunjava uslov 2 definicije (provjera na stvarnim TRAIN početcima traži
  TASK-052), pa minimum s uslovom 2 uključuje i TASK-052.
- **Puna verzija** (plus TASK-052, TASK-007 i završni VALIDATION/TEST): oko 8–10 dana.

Ovo je procjena autora, ne mjerenje. Zavisi od pregleda PR-ova i odluka tima.

## 2026-12-06 — TASK-048 faza A završena; tim bira fazu B

[Matrica pariteta](research/CA_CONTROL_PARITY.md) i ADR-063 (predloženo) su spremni za
pregled. Prije bilo kakvog koda tim bira jednu od opcija:
- (a) budžetski B-linija režim u native CA;
- (b) gradnja linije kroz vrijeme u bridgeu;
- (c) samo usklađivanje urbanog goriva, vjetra, izreza i seeda (P-10–P-13).

Prijedlog autora je (c) kao mali PR, pa (a) uz preregistraciju budžeta i scenarija.

Svaka promjena ponašanja ide test-prvo. Promijenjeni ugovor mora prvo promijeniti
odgovarajući test u `tests/test_ca_control_parity.py`, a zatim matricu. Nema treninga ni
otvaranja VALIDATION/TEST 2024 u ovom koraku. Ova grana je izvedena iz
`codex/action-value-pilot`, koji još nije u `main`-u.

## 2026-12-01 — TASK-049 je zatvoren; prije učenja razjasniti CA kontrolu

Posljednji nalaz je [TASK-049/ADR-062](research/ACTION_VALUE_ROBUSTNESS.md).
CA prosjek ostaje povoljan, ali jedna od tri spread realizacije je znatno slabija;
near/better kriteriji nisu prošli. LOO je razvojna provjera na ranije korištenom
TRAIN skupu, ne nezavisna potvrda. SimFire action-value rezultat je ispod reference.
Nema aktivnog runa. Rezultate i njihove granice ne mijenjati; pregledati kompaktni
JSON i audit opis u izvještaju prije planiranja novog eksperimenta.

**Predloženi sljedeći zadatak — TASK-048, još nije odobren:** napraviti samo
specifikaciju CA native-control i budžetske parnosti. Uporediti native CA s
common-control bridgeom za observation/forcing vrijeme, legalne akcije i maske,
potrošnju i trajanje linije, no-op, horizon, nagradu i završne maske. Prvi izlaz
treba biti tabela razlika i mali skup provjerljivih parity uslova; promjena
ponašanja ide tek poslije testa i zasebne odluke. Time bismo utvrdili šta agent
zaista može kontrolisati prije novog treninga.

Ne pokretati novi trening, parametrizaciju ili optimizer pretragu u sklopu ovog
hand-offa. Ne otvarati VALIDATION/TEST 2024 i ne miješati CA širenja s nezavisnim
požarima. Ako TASK-048 bude odobren, preregistrirati budžete i uparene scenarije
prije računanja; zatim prvo ispitati parity, pa odlučiti da li vrijedi nastaviti
učenje. `codex/action-value-pilot` commit `f14c35e5` je pushan; main/PR #22 nisu
mijenjani i nema mergea.

## 2026-11-28 — TASK-049 završen; odabrati narednu fazu

[Šira provjera i ograničenja](research/ACTION_VALUE_ROBUSTNESS.md), ADR-062.
CA pozitivan prosjek ostaje kroz tri širenja i LOO53/61, ali jedna realizacija
je znatno slabija i svi near/better kriteriji false. Nema aktivnog posla ili
razloga da se ponavlja isti run. Sve stare težine i nalazi sačuvani su nepromijenjeni.
Legacy suite je poslije344assertionsOK zapeo pri gašenju (SIGTERM/143); napomena i sample su u izvještaju. Za review koristiti kompaktan izvještaj; dalji kandidati ili učenje na više spread
realizacija zahtijevaju novi plan. TASK048 native control/budget parity ostaje
odvojen predloženi zadatak. Bez automatskog mergea ili otvaranja holdouta.

## 2026-11-28 — dovršiti TASK-049

[Plan i pokretanje](research/ACTION_VALUE_ROBUSTNESS.md). Jedan zamrznuti CA model,
dva dodatna spread seeda na16požara, pa LOO61 istog learnera. Prvo provjeriti lokalni
status aktivnog runa; ne pokretati duplikat ili pretraživati parametre. Poslije
audita zapisati sve rezultate i zaključiti širu provjeru. Realni holdouti zatvoreni.

## 2026-11-28 — pokušaj završen; review nalaza prije nove faze

[Rezultat, komande i ograničenja](research/ACTION_VALUE_PILOT.md), ADR-060.
Nema aktivnog računanja ili razloga za ponovno treniranje istog kandidata.
CA 14,74% prema 9,49% je pozitivan razvojni prosjek, ali frozen near/better kriterij
nije prošao zbog nesigurnosti. SimFire rezultat je slab. Za review prikazati oba.
`codex/action-value-pilot` čuva ovaj mali dodatak, PR22 ostaje neizmijenjen.
Sljedeći korak je odluka o integraciji i odvojenom planu za širu CA provjeru /
native control i budžete. Nema dodatne pretrage modela, automatskog mergea ili
novog otvaranja realnog VALIDATION/TEST2024. Lokalni audit i sve provjere su gotovi.

## 2026-11-24 — manja grana spremna za provjeru

[Opseg, nalazi i komande](research/CA_CORE_INTEGRATION.md), ADR-058. `codex/ca-core-integration` kreće izmaina
i nosi samo runtime jezgru/testove i kompaktan rezultat. Arhiva c4062a84 ostaje.
TASK046 završen18,49min; SF5,11%/CA6,36%, oba kriterija false. Nema aktivnog treninga.
Sljedeće je review manje grane i odluka o mergeu, potom poseban CA control/native parity
ugovor; bez novog optimizer testa ili automatskog treninga. TEST2024/noviVALIDATION zatvoreni.
Raniji zapisi ispod su historija i ne predstavljaju aktivne zadatke.


## Historijski handoff — 2026-11-12: prijedlog nakon faze 2

Faze 1 i 2 su gotove, a [pregled 2026-11-11](research/review-2026-11-11/SUMMARY.md) je
odgovorio na pet pitanja nakon ADR-032. Polazna tačka za novu osobu ili agenta je
[HANDOFF](../HANDOFF.md).

1. **Harun:** merge PR #19 (pregled i HANDOFF). Faze 1 i 2 su već u `main`-u (PR #17, #18).
2. **Harun odlučuje:**
   - kako se računa šteta kad linija zauzme ćelije koje bi izgorjele (sada „spašene“);
   - da li se pokreću TASK-029 i TASK-030 (samo TRAIN, eksploratorno, bez ADR-a);
   - ranije otvoreno: glavni simulator za poster, CA observation, faza 3.
3. **Sljedeći posao uz „da“** ([BACKLOG](BACKLOG.md)):
   - TASK-028: pomoćna funkcija za ocjenu s naplatom linije (test prije koda);
   - TASK-029: iscrpna B=1 tablica (33 niza po požaru), pilot na 20 TRAIN požara mora dati
     iste ishode kao TRAIN benchmark, pa svih 98 (ukupno ~1,5 h na 4 procesa);
   - TASK-030: offline ocjena pravila, selektora i tabelarnog RL-a uz LOO po požaru; nastaviti
     samo ako je dobitak izvan podešavanja ≥30 ha i ≥25% jaza.
4. Planer, B=2/B=4, novo korištenje VALIDATION-a i novi trening traže ADR prije pokretanja.

## 2026-11-10: faze 1 i 2 su gotove; čekaju se korisnikove odluke

Faza 2 je izvedena po ADR-030 §4 na zamrznutom zapisu: nijedan od šest primarnih testova ne
odbacuje nultu hipotezu, a osnovni PPO se ne razlikuje od nasumične legalne linije ni od
najbolje TRAIN heuristike (intervali su široki). Brojevi su u [ADR-032](specs/DECISION_RECORDS.md) i
[STATUS](STATUS.md).

1. **Korisnik:** pregled i merge PR-a faze 1 (`f/task-026-stage-1`), zatim PR-a faze 2
   (`f/task-026-stage-2`, otvoren prema grani faze 1).
2. **Korisnik odlučuje prije faze 3:** koji je simulator glavni za poster, i da li sintetički
   CA smije posmatrati forcing tekućeg koraka (`src/wildfire_rl/synthetic_env.py`;
   HANDOFF_STAGE_1_2, §8).
3. **Pitanja koja je faza 2 otvorila** (nisu odlučena, ne mijenjaju ADR-030 §4):
   - Većina politika nauči jedan fiksan smjer. Da li vrijedi duži trening ili drugačiji
     observation, ili se nalaz prijavljuje kakav jeste.
   - Nasumična legalna linija je jedna realizacija (isti seed u svakom scenariju). Prosjek
     preko više nasumičnih seedova bio bi pošteniji komparator, ali to je nova odluka.
   - `downwind` je na VALIDATION-u bolji od `advancing_front`, koji je izabran na TRAIN-u s
     razlikom od 6.7 ha.
4. Zaostali worktreeji se uklanjaju samo uz korisnikovo „da“.

## 2026-11-09: faza 1 PASS (ADR-031)

Gate na TRAIN-u je prošao po ADR-030 §3: zamrznut je WAF 0.10 / ROS 1.0
(`configs/frozen/feds-simfire-growth-gate-freeze-v1.json`, sha256 `7639e3a9…`), a VALIDATION
je ocijenjen jednom. Brojevi i granice su u [ADR-031](specs/DECISION_RECORDS.md) i
[STATUS](STATUS.md).

1. **Korisnik:** pregled i merge PR-a faze 1 (grana `f/task-026-stage-1`).
2. **Faza 2 (autonomno):** grana `f/task-026-stage-2`, izvedena iz grane faze 1.
   Trening po ADR-026 sa 10 seedova, TRAIN benchmark za izbor heuristike, jedan VALIDATION
   benchmark, analiza po ADR-030 §4 i broj epizoda u kojima linija spali više od no-op-a.
   Komande su u [HANDOFF_STAGE_1_2](HANDOFF_STAGE_1_2.md), §6. Rezultat ide u novi ADR i EXP-020.
3. **Faza 3 ne kreće** bez korisnikove odluke o glavnom simulatoru i o observationu u
   sintetičkom CA (HANDOFF_STAGE_1_2, §8).

Zamrznuti zapis je free-burning scenarij koji prolazi unaprijed zadano pravilo, ne kalibrisan
model: na nerastućim požarima znatno prerasta opaženo. To ograničenje važi i za fazu 2.

## 2026-11-09: rezultati ADR-022–028 su nevažeći, prvo ispravke (ADR-029)

Revizija PR-ova #3–#5 našla je grešku u gridMET uzorkovanju: 97/99 TRAIN i 19/20
VALIDATION požara dobili su vrijeme drugog požara. Greška je ispravljena (PR #3), PR-ovi
#3–#5 su spojeni u `main` kao historija, a **brojevi iz ADR-022–028 se ne citiraju** dok
se ne ponove. Detalji i potpun spisak grešaka: [ADR-029](specs/DECISION_RECORDS.md).

**Redoslijed.** Ispravke TASK-021–024 su urađene, nezavisno revidirane, popravljene i
spojene 2026-11-09 (PR-ovi #8, #9, #12, #11); pravila koja su pritom precizirana su u
dopunama ADR-030.
1. **TASK-021 — CI: urađeno (PR #8).** Posao `numeric` pokreće sve testove osim
   SimFire/sb3/lokalnih podataka; preskočeni testovi moraju tačno odgovarati
   `tests/ci_expected_skips.txt`.
2. **TASK-022 — metrike i gate: urađeno (PR #9).** IoU samo rasta, downwind elipsa od vodeće
   ivice fronta, `growth_gate` po ADR-030 §3 (rastući požari, IoU po požaru zbirno kroz
   četiri tačke).
3. **TASK-023 — SimFire okruženje: urađeno (PR #12).** Linije bez dijagonalnih rupa, budžet po
   dužini, linija ne "štedi" kad čeka i drži do efektivnih 980 ft/min, agent vidi gridMET
   dan strogo prije sljedećeg segmenta (novi pre-start zapis), statistika ADR-030 §4,
   checkpointi vezani za postavke, ista zaštita VALIDATION-a i fiksni korak od 5 min u
   no-op putanji, lokalni RNG.
4. **TASK-024 — sintetički CA: urađeno (PR #11).** Napredak vezan za ćeliju, ćelije linije
   u no-op otisku se plaćaju i u nagradi, prihvat po ADR-030 §5, test na stvarnim
   slučajevima je opisni s unaprijed zadanom heuristikom.
5. **TASK-025 — odluke: urađeno u [ADR-030](specs/DECISION_RECORDS.md).** Agent vidi
   vrijeme prethodnog segmenta; umanjenje linije se skalira s korakom, a korak je fiksno
   5 minuta; gate se mjeri IoU-om rasta na požarima koji rastu (≥1.10× površine za 48h)
   prema downwind elipsi, bez dodira s rubom; benchmark ima 10 seedova i glavna poređenja
   PPO prema nasumičnoj liniji i najboljoj TRAIN heuristici (tačni test, Holm); u CA je
   glavni ishod spašena površina, a sigurnost uslov neinferiornosti; sugar-pine ostaje,
   columbus ispada (98 TRAIN).
6. **TASK-026 — ponovno pokretanje u tri faze, svaka uz izričit nalog (ADR-030 §7).**
   Faza 1 bez treninga (manifest bez duplikata, nove gridMET vrijednosti s hashom, gate,
   zamrzavanje, jedna VALIDATION ocjena) tek kad su TASK-021–024 spojeni i FEDS vremenska
   zona provjerena. Faza 2: SimFire benchmark i studija budžeta. Faza 3: ponovni trening CA
   politika, tek nakon odluke koji je simulator glavni za poster.
7. **TASK-027 — spojeno (PR #15, 2026-11-09), nakon nezavisne revizije.**
   Columbus je isključen pravilom u generatoru manifesta (98 TRAIN, 20 VALIDATION). FEDS `t`
   je oznaka VIIRS prolaza u lokalnom sunčevom vremenu, ne UTC; korisnik je izabrao preračun
   01:30/13:30 lokalno → UTC po dužini ([dopuna ADR-030](specs/DECISION_RECORDS.md),
   [dokazi](research/SIMFIRE_ENVIRONMENT.md)). Novi gridMET fajl: sha256
   `7a51aadd46b894d9cd80835d7953107271b3182c776d7bb464d7abae826afac1`, manifest
   `013be9a1…`. RNG reset je riješen u TASK-023.

**Faze 1 i 2, autonomno (dopuna ADR-030 o autonomiji); faza 1 je izvedena, vidi vrh.** Agent smije sam
pokrenuti gate, zamrzavanje i jednu VALIDATION ocjenu, a fazu 2 samo ako gate prođe; merge
i faza 3 ostaju korisnikovi. Prompt s komandama, uslovima zaustavljanja i izvještajem:
[HANDOFF_STAGE_1_2](HANDOFF_STAGE_1_2.md). Fajl s vremenom (`7a51aadd…`) je u
`.local/backups/gridmet/` glavnog klona; kopira se u `.local/gridmet/` worktreea i provjerava hash.

Paralelni PR-ovi (TASK-021–024) ne mijenjaju zajedničke fajlove znanja (STATUS,
NEXT_SESSION, BACKLOG, log, agent ulazi); promjene opisuju u PR-u, a znanje se ažurira pri
merge-u.


## Najnovije — 2026-11-05: sintetički CA (ADR-028), grana `codex/synthetic-ca-training`

**Stanje.** policy-v1 je zaključan (hash u `reports/synthetic/policy-v1.sha256`; težine su prilog draft releasea
`synthetic-policy-v1`, lokalno u ignorisanom `.local/synthetic/locked/`; preuzimanje u
[HANDOFF](../HANDOFF.md)). Jednokratni test na stvarnim slučajevima je
izveden. Svaki novi checkpoint koji ide na stvarne slučajeve prvo se zaključava i
prijavljuje kao nova verzija, jer višestruki pokušaji na istih 119 slučajeva unose selekciju.

**Odluke za tim:**
- Da li je izjednačenje s heuristikom dovoljno za poster ili tražimo agenta koji je
  pobjeđuje. Kandidati za to: DAgger, duži fine-tuning, više sjemena, više jedinica i
  oracle baseline.
- Da li heuristike treba povezati s doktrinarnim izvorima (vidi "Porijeklo heuristika" u
  spec dokumentu).

**Tehnički nastavak:**
1. DAgger umjesto čiste imitacije, pa PPO s value pre-trainingom.
2. Ablacija doslovne "growth trend" nagrade, za objašnjenje u radu.
3. Vizualizacija epizoda je urađena: `scripts/synthetic_case_viewer.py` (lokalni viewer,
   politika naspram no-op na jednom stvarnom startu, s FEDS obodima).

**Komande** (iz roota worktreea, `PY=.local/simfire-venv/bin/python`, `PYTHONPATH=src`):
`scripts/evaluate_synthetic_policies.py`, `scripts/train_synthetic_ppo.py`,
`scripts/bc_warm_start.py`, `scripts/evaluate_real_cases.py --policy-locked`,
`scripts/diagnose_synthetic_calibration_gap.py --all --policy-locked`,
`scripts/synthetic_case_viewer.py`. Tačne argumente stvarnih runova daje [HANDOFF](../HANDOFF.md).


## Trenutno stanje — 2026-11-04

Grana `codex/overnight-steps-5-8` je izvedena iz `codex/fireline-simfire-benchmark`
(PR #3) i sadrži korake 5–8. Ništa nije spojeno u `main`. Lokalni ulazi, venv, modeli i
puni izvještaji su u ignorisanom `.local/` na Harunovom računaru; obnova je opisana u
[environment recordu](research/SIMFIRE_ENVIRONMENT.md).

1. **Gate (korak 5) je FAIL.** Dijagnoza i preregistrovana mreža su u ADR-023/024.
   Zamrznuti gate zapis gotovo ne širi vatru. Strogo pravilo je strukturno naklonjeno
   persistence referenci jer su mnogi FEDS požari stvarno zaustavljeni.
2. **Validation (korak 6)** je skoriran jednom po zapisu. Stress zapis (WAF .01 / ROS 1.0)
   prolazi strogo pravilo na 20 VALIDATION slučajeva, iako je pao na TRAIN-u.
3. **Intervencije i benchmark (korak 7, ADR-025)** postoje i testirani su.
4. **Prilagodba budžetu (korak 8, ADR-026/027)**: osnovni PPO pobjeđuje no-op, fine-tuning
   po budžetu ne daje mjerljivu korist, a downwind heuristika je jednako dobra ili bolja.
   Sve je simulatorski i eksploratorno.

## TASK-019 hipoteze — šta je provjereno (pozitivno i negativno)

| Hipoteza | Provjera | Rezultat |
|---|---|---|
| Nepotpune/izmijenjene FEDS arhive | MD5 svih 6 slojeva nakon prekinutog sekvencijalnog preuzimanja (exit 144 = namjerno ugašen i zamijenjen paralelnim) | sve OK, nema `.partial` |
| Vremensko poravnanje 0–48h | svih 119 epizoda: start maske = prvi FEDS timestamp, četiri razmaka od tačno 12h; runner provjerava start | OK |
| Konvencija vjetra | gridMET `th` je odakle puše; kod rotira +180° u SimFire smjer kuda; jedinični test; `vs` m/s → ft/min × WAF | OK; smjer nije uzrok (dijagnoza: deficit nije u smjeru nego u tome koji požar raste) |
| Isti grid za SimFire, persistence, elipsu | isti 256×256/180 m raster, isti `all_touched`, ista inicijalna maska u sve tri metode | OK |
| Nulti vjetar (sanity) | WAF 0 na 99 TRAIN (ADR-022): IoU .4768, i dalje raste u ~63% timepointa | rast bez vjetra postoji (Rothermel + nagib); potvrđuje pretjeran rast na statičnim požarima |
| Ulazi drugačiji od Belminovih | 99/99 LANDFIRE/maski + 9 gridMET identični hashovi; WAF .01 reproduciran tačno | nije uzrok |
| Prag paljenja / vijek ćelije | ROS × WAF mreža (ADR-023) | smanjuje lažni rast, ali do persistence se dolazi tek gašenjem skoro svega; FAIL |
| Trening samo na TRAIN | env odbija ne-TRAIN bez eksplicitnog `split`; trening skripta fiksira `split="train"` | OK |

Neprovjereno: vremenska zona FEDS `t` (pretpostavka UTC; TASK-027 je kasnije pokazao da nije UTC), finija vlaga goriva od `fm100`,
model zaustavljanja/gašenja. **Svi rezultati koraka 7–8 su "gate FAIL, nije mjerodavno"**
u smislu kalibracije; validation je preuzet i skoriran po korisnikovom odobrenju za
eksploratorni nastavak (ADR-024).

**Ako TASK-019 popravka učini da gate prođe:** prvo ponoviti gate na TRAIN-u, tek onda
validation, a eksploratorne rezultate koraka 6–8 označiti kao zastarjele (ADR-024 dopuna).

## Odluke za tim (ne donositi ih bez korisnika)

- Prihvatiti li stress scenarij kao radni simulator za predaju ili tražiti growth-aware
  gate, npr. ocjenu samo na požarima koji u FEDS-u rastu ili jednostavan model
  zaustavljanja/gašenja, prije bilo kakve tvrdnje o kalibraciji.
- Spojiti li ovu granu u PR #3 ili je držati kao zaseban draft PR.
- Šta od TASK-007 (prioritetna područja) i TASK-020 (gradnja linije kroz vrijeme, više
  linija po odluci) ulazi u obim prije postera.

## Najkorisniji tehnički nastavak

1. **Jači signal budžeta:** dozvoliti više jedinica po 12h odluci ili duži aktivni vijek
   ćelije, da veći budžet ima gdje djelovati. To je nova preregistracija (novi ADR), a ne
   izmjena ADR-026.
2. **Više seedova i koraka** ako tim želi uže intervale. Trenutni trošak je oko 8 odluka/s
   na 7 procesa.
3. **TASK-007:** težina prioritetnih ćelija u nagradi i ablacija ukupne naspram
   prioritetne štete.
4. **TASK-009:** grafikon `reports/real-fire-data/feds-simfire-policy-benchmark-v1.png` i
   ADR-027 tabela su polazište za poster. TEST 2024 otvoriti tek za završni obračun s
   unaprijed zaključanim politikama.

## Komande

Sve iz roota worktreea, uz `PYTHONPATH=src`, `SDL_VIDEODRIVER=dummy`, `OMP_NUM_THREADS=1`
i `MPLCONFIGDIR=.local/mpl-cache`:

```sh
scripts/run_budget_adaptation_experiment.sh            # trening po ADR-026 (SEEDS, BASE_STEPS, FT_STEPS)
OUT=.local/bench/NEW.json scripts/run_budget_adaptation_benchmark.sh
.local/simfire-venv/bin/python scripts/analyze_budget_adaptation.py .local/bench/NEW.json
.local/simfire-venv/bin/python scripts/plot_budget_benchmark.py .local/bench/NEW.json --out .local/bench/NEW.png
```

## Provjere prije predaje

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src .local/simfire-venv/bin/python -m unittest discover -s tests
PYTHONPATH=src python3 -m wildfire_rl.cli --config configs/smoke.json --out runs/NEW-ID
python3 scripts/validate_knowledge.py --strict
UV_CACHE_DIR=.local/uv-cache uv pip check --python .local/simfire-venv/bin/python
git diff --check
```

Ne otvarati TEST 2024. Ne pokretati plaćeni compute, push u tuđu granu ili merge bez
korisnikovog naloga. CFSDS/Cell2Fire rezultati ostaju historijski i odvojeni.
