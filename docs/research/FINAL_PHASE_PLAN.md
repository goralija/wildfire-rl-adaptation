---
type: Playbook
title: "Program završne faze: stvarni FEDS požari (faze 4–6), korak po korak"
description: "Šta je urađeno, šta je ostalo i kako tačno ide završna faza: stvarni TRAIN 2018–2019 (faza 4), VALIDATION 2023 jednom (faza 5), TEST 2024 jednom (faza 6), uslovi prelaska, odluke, komande, raspored i rizici. Historijski plan od 2026-12-15. Faze 4–6 su završene."
status: historical
sources:
  - resource: /docs/research/ROADMAP_AFTER_TASK051.md
  - resource: /docs/research/PROJECT_REMAINING_WORK.md
  - resource: /docs/research/FINAL_REPORT_SYNTHETIC.md
  - resource: /docs/specs/DECISION_RECORDS.md
  - resource: /docs/research/PROTOCOL.md
---
# Program završne faze: stvarni požari (faze 4–6)

**Plan od 15. decembra 2026.** Faze 4–6 završene su 17. decembra prema ADR-083–085.
Komande ispod čuvaju tadašnji postupak. Za pregled koristiti
[dnevnik eksperimenata](EXPERIMENT_LOG.md) i [završni izvještaj](FINAL_REPORT.md).
VALIDATION i TEST su već ocijenjeni po jednom.

## 1. Šta smo do sada odradili

| Dio | Rezultat | Odluke |
| --- | --- | --- |
| Platforma | sintetički CA simulator `dispatch` (buldožeri, odluke u 0/12/24/36 h) | ADR-065–070 |
| RQ-001 / H1: fine-tuning po budžetu | odgovoreno: nema dokazive koristi; hibrid (pravilo prvo, pa agent) iznad pravila kod svih 10 agenata, ispod praga | ADR-071–080 |
| RQ-002 / H2: prioritetna područja | **potvrđeno:** agent s težinom zone gubi 4,0 pp manje zone, bez cijene, svih 10 agenata | ADR-081–082 |
| Izvještaj, grafikoni, poster | gotovo, s naglaskom na postignuto | [izvještaj](FINAL_REPORT_SYNTHETIC.md) |
| Kod i ponovljivost | testovi prije koda, zamrznuti configovi, manifesti, svi PR-ovi spojeni (#30–#35) | — |

## 2. Šta je ostalo (prema početnom planu i timskoj definiciji „gotovo")

| # | Šta | Zašto | Uslov |
| --- | --- | --- | --- |
| 1 | **Faza 4:** stvarni TRAIN 2018–2019 (98 požara) | protokol (stvarni podaci) i **uslov 2 definicije „gotovo"** | odluka tima je donesena; razlog ide u ADR-083 |
| 2 | **Faza 5:** VALIDATION 2023 (20 požara), jednom | protokol | faza 4 tehnički ispravna i prolazi kapiju iz ADR-083 |
| 3 | **Faza 6:** TEST 2024, jednom, na kraju | protokol (konačna tvrdnja) | faza 5 zapisana; tim odluči |
| 4 | Završetak: izvještaj i poster sa stvarnim podacima, Google dokument, merge, backup `.local`, odbrana | uslov 4 definicije | sve iznad |

**Minimum za „uspješno završeno":** faza 4 + završetak (uslov 2 traži *provjeru*, ne pozitivan
ishod). **Puna verzija iz protokola:** faze 4, 5 i 6 + završetak.

## 3. Odluke prije starta (korisnik / tim, prije koda)

| # | Odluka | Prijedlog |
| --- | --- | --- |
| D1 | Razlog za fazu 4 (prag ADR-079 nije prođen) | uslov 2 timske definicije „gotovo" + protokol predviđa stvarne podatke + pitanje profesora |
| D2 | Politike | hibrid A (10 v3 modela) i `downwind` primarno; 8 sektorskih pravila i v3 sam opisno; P (H2 agent) opisno sa stvarnim urbanim gorivom kao zonom |
| D3 | Faktor vjetra (midflame / 10 m) | **0,10**, isto kao trening (`dispatch`) i zamrznuti ADR-031; stari default stvarnog adaptera je 0,3 |
| D4 | Filter rasta | ≥ 500 no-op ćelija kao u treningu; svi požari ispod se izvještavaju opisno |
| D5 | Varijante širenja po požaru | 2 (sol `TASK052-train`), kao T2/T3 |
| D6 | Kapija za VALIDATION | tehnička provjera prolazi **i** hibrid A nije lošiji od `downwind` na TRAIN-u (prosjek ≥ 0 pp na B=2) **i** sigurnost jednaka |
| D7 | Veličina mape | **cijeli raster 256×256** (180 m, kao trening v3) umjesto starog isječka 128×128 iz `synthetic_real_cases`; svih 98 rastera je 256×256, nijedna početna vatra ne dodiruje rub (medijan 116 ćelija do ruba, 1 požar bliže od 20) |

## 4. Faza 4 — stvarni TRAIN (TASK-052)

**Šta već postoji (provjereno 2026-12-15 samo čitanjem, bez simulacije):**
- `synthetic_real_cases.load_real_episode_specs` učitava **svih 98 TRAIN požara** (LANDFIRE gorivo i
  teren, FEDS početni obod i front, gridMET vrijeme) kao isječak **128×128** ćelija od 180 m, s
  60 h vremena (48 + 12), što odgovara `dispatch` horizontu.
- Početna vatra: medijan 193 ćelije (12–5.373); kod 3 požara početna vatra izlazi iz isječka 128×128.
- **Rasteri su 256×256 (180 m) za svih 98 požara** — ista veličina mape kao trening v3. Na cijelom
  rasteru nijedna početna vatra ne dodiruje rub (medijan 116 ćelija do ruba). Zato se predlaže D7:
  koristi se cijeli raster, a isječak 128×128 se napušta (uklanja i problem 3 požara izvan isječka).
- **Stvarno urbano gorivo (kod 91)** postoji u isječku 128×128 kod **60 od 98** požara (medijan 2 ćelije,
  najviše 5.717); na 256×256 se broji ponovo u koraku 4.5, prije ikakvog poređenja.
- Ulazi su na disku u `.worktrees/task-056-ca-vs-simfire/.local/` (`feds-simfire-cases/`, 98 slučajeva,
  39 MB; `gridmet/feds-episode-weather-train-v1.json`).
- Okruženja: učitavanje rastera traži `rasterio` (**`.venv`**), a modeli traže `torch`
  (**`.local/rl-venv`**). Zato dva koraka: priprema slučajeva u `.venv` → pickle → ocjena u `rl-venv`.

**Koraci:**

| # | Korak | Ko | Vrijeme |
| --- | --- | --- | --- |
| 4.1 | ✓ Odluke D1–D7, ADR-083 prihvaćen, zamrznuti config (2026-12-15) | korisnik + agent | gotovo |
| 4.2 | Testovi prije koda: adapter `EpisodeSpec` → `LineCase` (vrijeme 60 h, vjetar 0,10, oblik mape), `dispatch` na 256×256 (cijeli raster), B=1 provjera hibrida, odbijanje TEST-a — ✓ 26 testova | agent | gotovo |
| 4.3 | Kod: `src/wildfire_rl/real_cases.py` (adapter), `scripts/run_task052_real_train.py` (`prepare` u `.venv`, `run` u `rl-venv`, analiza) — ✓ | agent | gotovo |
| 4.4 | ✓ Kopija ulaza u glavni `.local` | korisnik | gotovo |
| 4.5 | ✓ `prepare`: 98/98 učitano, 46 požara (81 varijanta) prolazi filter | korisnik (`.venv`) | 77 s |
| 4.6 | `run`: hibrid A i `downwind` na B=1, 2, 4; v3, 8 pravila i urbani podskup (P, `toward_zone`) na B=2 | korisnik (`rl-venv`, 3 radnika) | ✓ 52 min |
| 4.7 | ✓ Dopuna ADR-083: kapija D6 prolazi (A − `downwind` B=2 +0,07 pp, B=1 tačno, sigurnost jednaka) | agent | gotovo |

**Rizici i šta radimo:**
- **Malo požara prođe filter od 500 ćelija** (vjetar 0,10 i stvarno gorivo mogu dati sporiji rast): broj se zapisuje; ako ih je manje od 20, odlučujemo prije ikakvog poređenja (ADR dopuna).
- **Ista mapa kao trening (D7, 256×256):** veličina mape više nije razlika; razlika ostaje stvarno
  gorivo, teren, oblik početne vatre i vrijeme. Zato je TRAIN razvojni skup: smije se gledati više puta.
- **Požar blizu ruba (1 bliže od 20 ćelija):** ako vatra stigne do ruba, to se zapisuje; požari se ne
  izbacuju poslije rezultata.

## 5. Faza 5 — VALIDATION 2023 (20 požara), jednom

| # | Korak | Vrijeme |
| --- | --- | --- |
| 5.1 | ✓ ADR-084: neinferiornost u granici 2 pp, pa „bolji" samo uz test; test od 5 požara (2026-12-17) | gotovo |
| 5.2 | ✓ Ulazi: FEDS 2023, LANDFIRE (servis LF2022 ukinut → provjerena ranija gradnja, 20/20), gridMET 2023, vrijeme | gotovo |
| 5.3 | ✓ `prepare` (7 požara prolazi) + **jedno** pokretanje (10 min) | gotovo |
| 5.4 | ✓ Presuda `not_worse`: A − `downwind` B=2 −0,16 pp [−0,67; +0,14] | gotovo |

Ograda koja ide u izvještaj: istih 20 požara je jednom korišteno u SimFire studiji (ADR-031/032),
za drugu politiku i drugi simulator.

## 6. Faza 6 — TEST 2024, jednom, na kraju

| # | Korak | Vrijeme |
| --- | --- | --- |
| 6.1 | ADR-085: odluka tima da se TEST otvara + preregistracija | ~1 h |
| 6.2 | TEST kohorta 2024 istim pravilima kao TRAIN/VALIDATION (`build_feds_episode_manifest.py`) | ~1–2 h |
| 6.3 | Svjesno otvaranje TEST-a u kodu (danas ga `feds_simfire_setup` odbija), samo uz ADR-085 | ~1 h |
| 6.4 | Preuzimanje ulaza 2024 i gridMET 2024, `prepare`, **jedno** pokretanje | ~1–2 h |
| 6.5 | Rezultat u ADR-085 | ~1 h |

## 7. Završetak

- Izvještaj: novi odjeljak „Stvarni požari" (TRAIN razvojno, VALIDATION i TEST po planu), sažetak.
- Poster: kartica i tabela za stvarne požare.
- Google dokument usklađen sa završnim stanjem; STATUS, historija, BACKLOG.
- Merge (Harun ili uz izričitu dozvolu), backup `.local` (modeli su samo na disku C:), odbrana.

## 8. Raspored

| Dan | Agent | Korisnikov terminal |
| --- | --- | --- |
| 1 (veče) | odluke D1–D7 → ADR-083 i config → testovi → kod | 4.4 kopija ulaza, 4.5 `prepare` |
| 2 | provjera pripreme, analiza | 4.6 `run` (~2–4 h); zatim razvojni izvještaj i kapija |
| 3 | ADR-084, priprema VALIDATION | 5.2 preuzimanje, 5.3 jedno pokretanje |
| 4 | ADR-085, TEST kohorta i otvaranje | 6.4 preuzimanje i jedno pokretanje |
| 5 | izvještaj, poster, Google dokument, merge | backup `.local` |

Procjena: ~4–5 radnih dana; računanje je kratko (nema treninga na stvarnim podacima). Svaka faza
ima kapiju: ako ne prođe, rezultat se zapisuje i tim odlučuje.

## 9. Pravila koja važe do kraja

- Plan, mjera i prag u ADR-u **prije** mjerenja; poslije se ne mijenjaju i požari se ne izbacuju.
- TRAIN smije više puta; VALIDATION i TEST po jednom.
- Na stvarnim podacima se ne trenira.
- Testovi prije koda; testovi s torch-om u `tests/ci_expected_skips.txt`.
- Dugi runovi iz korisnikovog terminala, najviše 3 radnika.
- Commit i push poslije svakog koraka; jedan PR za cijelu završnu fazu.
