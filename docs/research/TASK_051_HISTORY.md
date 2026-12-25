---
type: Research Note
title: "TASK-051 i nastavak istraživanja (2026-12-07 do 2026-12-17)"
description: "Razvoj i ocjena agenta, hibrid A na T2, prioritetna zona na T3 i završna provjera u simulatoru s početnim uslovima iz FEDS-a."
status: current
sources:
  - resource: /docs/specs/DECISION_RECORDS.md
  - resource: /docs/research/TASK_051_PLAN.md
  - resource: /docs/research/TASK_051_DIAGNOSIS.md
  - resource: /docs/research/TASK_051_LOSS_ANALYSIS.md
  - resource: /docs/research/TASK_051_RESTORE_V2.md
  - resource: /docs/research/ROADMAP_AFTER_TASK051.md
  - resource: /reports/synthetic/task-051-budget-learning-v1.json
  - resource: /reports/synthetic/task-051-learncheck-v1.json
  - resource: /reports/synthetic/task-051-tuning-v1.json
  - resource: /reports/synthetic/task-051-diagnosis-v1.json
  - resource: /reports/synthetic/task-051-signal-check-v1.json
  - resource: /reports/synthetic/task-051-learncheck-v2.json
  - resource: /reports/synthetic/task-051-learncheck-v3.json
---
# TASK-051: potpuna historija razvoja

Odjeljci 1–15 prate TASK-051 i TASK-057. Odjeljak 16 obrađuje prioritetnu zonu (TASK-007),
a odjeljci 17–19 provjere na podacima FEDS (TASK-052). Odluke su u
[ADR-071 do ADR-085](../specs/DECISION_RECORDS.md).

## Pitanje

> Može li RL agent koji raspoređuje B jedinica protiv požara spasiti više od jednostavnih pravila, i
> pomaže li dodatni trening (fine-tuning) za zadani B?

U simulatoru `DispatchLineEnv` agent u 0, 12, 24 i 36 h bira jedan od osam sektora ili
preskače intervenciju. Spašeni udio mjeri se u odnosu na isti požar bez intervencije.
Trening je bio sintetički. U završnim provjerama početna stanja dolaze iz FEDS-a,
a širenje požara i učinak intervencija i dalje simulira CA model.

## Pregled sintetičkih faza do prve sinteze

| # | Faza | Datum | Ishod | Koristi se u zaključku? | Zapis |
|---|---|---|---|---|---|
| 1 | Plan i freeze | 07–08.12 | plan v1 zamrznut | da (okvir) | ADR-071/072, config v1 |
| 2 | Review prije treninga | 08.12 | 3 bitna buga popravljena | da (ispravnost) | ADR-072 dopuna |
| 3 | Provjera učenja v1 | 08.12 | **FAIL**, agent se ne pomjera | ne (negativan nalaz) | learncheck-v1 |
| 4 | Podešavanje učenika | 08–09.12 | **NONE**, agent uči, ali nije bolji od slučajnog | ne | ADR-073, tuning-v1 |
| 5 | Dijagnoza | 09.12 | **uzrok pronađen** | da | TASK_051_DIAGNOSIS, diagnosis-v1 |
| 6 | Provjera signala | 09.12 | S1/S2 (buldožer) prolaze, S0 (ručne ekipe) ne | da | ADR-074, signal-check-v1 |
| 7 | v2 (S2, K1, 20k) | 09.12 | **FAIL**, agent na nivou `downwind` | da (korak) | ADR-075, learncheck-v2, tag v2 |
| 8 | v3 (S2, K1e, 60k) | 10.12 | **PASS** na trening požarima | da (korak) | ADR-076, learncheck-v3, tag v3 |
| 9 | Puni run v3 i test | 10–11.12 | **nijedan primarni test ne prolazi**; sigurnost OK | **da (konačni rezultat)** | ADR-077, budget-learning-v1 |
| 10 | Analiza gubitaka | 12.12 | gubitak nose rijetki požari; prva odluka | da (opisno) | TASK_051_LOSS_ANALYSIS |
| 11 | Plan dalje | 12.12 | faze A → B → sinteza → stvarni podaci | — | ADR-078, ROADMAP_AFTER_TASK051 |
| 12 | TASK-057 faza 1: preregistracija A i B, T2 | 12.12 | plan zamrznut prije T2; T2 = 187 požara | da (okvir) | ADR-079, task-057-hybrid-v1, T2 manifest |
| 13 | TASK-057 faza 2a: hibrid A na T2 | 12–13.12 | +0,89 pp (B=2), +0,60 pp (B=4); prag nije prođen; opisno bolji na većini požara | **da (rezultat)** | ADR-079 dopuna, task-057-hybrid-A-v1 |
| 14 | TASK-057 faza 2b: dotrening B na T2 | 13.12 | B +0,64 / +0,19 pp; nijedan od 4 testa ne prolazi (Holm); B − A negativno | **da (rezultat)** | ADR-080, task-057-hybrid-B-v1 |
| 15 | Faza 3: sinteza (TASK-009) | 13.12 | izvještaj, 6 grafikona, poster | — | FINAL_REPORT_SYNTHETIC, reports/figures |

## Tok ideja i odluka do prve sinteze

Svaki red je jedan korak. **Ko je odlučio** je prepisano iz statusa ADR-a; „po pravilu“ znači da je
ishod mehanički slijedio kriterij zapisan prije mjerenja.

| # | Ideja / pitanje | Zašto | Ko je odlučio | Rezultat (na čemu) | Šta je slijedilo |
|---|---|---|---|---|---|
| 1 | PPO uči raspored B jedinica, fine-tune po B (C1–C3) | pitanje profesora; budžet djeluje na većim požarima (ADR-068) | plan predložen (ADR-071), korisnik odobrio 2026-12-07 (ADR-072) | — | review prije runa |
| 2 | review prije 35 h runa | izbjeći skup uzaludan run | korisnik (ADR-072 dopuna) | 3 buga popravljena prije treninga | provjera učenja v1 |
| 3 | provjera učenja v1 (ručne ekipe) | da li agent uopšte uči | po pravilu (ADR-072 dopuna) | **FAIL** na TRAIN: 2,3–2,8% naspram slučajnog 2,6% | podešavanje |
| 4 | podešavanje učenika K1–K3 | optimizer se nije pomjerao | korisnik 2026-12-08 (ADR-073) | **NONE** na TRAIN: uči, ali nije bolji od slučajnog | dijagnoza |
| 5 | dijagnoza: zašto nema učenja | treba uzrok, ne nova podešavanja | korisnik | ekipe grade ~4 ćelije linije; izbor zavisi od neopaženog seeda | provjera signala |
| 6 | **buldožeri** i veći standoff (S1/S2), provjera signala bez učenja | s ručnim ekipama nema šta da se nauči | korisnik 2026-12-09 (ADR-074); S2 izabran po pravilu | S1, S2 prolaze; naučiva je samo **druga odluka** (+2–3 pp) | v2 |
| 7 | v2: S2, K1, 20k odluka | prva postavka s naučivim signalom | po pravilu ADR-074 (ADR-075) | **FAIL** na TRAIN: agent = `downwind` | odluka korisnika |
| 8 | v3: više istraživanja (K1e), 60k odluka | „moramo nadmašiti `downwind`“ | korisnik 2026-12-09 (ADR-076) | **PASS** na TRAIN: +1,6 do +1,8 pp | puni run |
| 9 | puni run v3, test na 56 novih požara | pošteni test generalizacije | po planu (ADR-077) | **nijedan primarni test**: −1,65 pp (B=2); sigurnost OK | analiza gubitaka |
| 10 | analiza gubitaka (opisno) | zašto se prednost nije prenijela | korisnik | agent mijenja prvu odluku u 75% slučajeva i tu gubi | plan tima |
| 11 | **hibrid A** (prva odluka pravilu) i **dotrening B** (samo odluke od 12 h); novi test skup od 187 požara | prva odluka je nenaučiva (ADR-074), a tu agent gubi | korisnik i tim 2026-12-12 (ADR-078) | — | preregistracija |
| 12 | preregistracija A i B, T2 | plan prije podataka | po ADR-078; mjera i B=2/B=4 korisnik 2026-12-12 (ADR-079) | T2: 187 požara | 2a |
| 13 | hibrid A na T2 | bez treninga | po planu (ADR-079 dopuna) | +0,89 / +0,60 pp; prag nije prođen; bolji na 108/117 od 187 | 2b po planu |
| 14 | dotrening B na T2 | agent u A vidi stanja na koja nije treniran | po planu (ADR-080) | +0,64 / +0,19 pp; prag nije prođen; B − A negativno | sinteza, pa odluka tima o fazi 4 |
| 15 | sinteza: izvještaj, grafikoni, poster | plan ADR-078 (faza 3 ide uvijek) | po planu | [FINAL_REPORT_SYNTHETIC](FINAL_REPORT_SYNTHETIC.md) | **odluka tima o fazi 4** |

**Gdje su rezultati mjereni:**
- **TRAIN (in-sample):** koraci 3, 4, 7, 8. Ovo je uloga „validacije“: biranje i provjera prije
  testa.
- Prvi sintetički test obuhvatio je 56 požara (korak 9). Na T2 su ocijenjeni hibrid A i
  dotrening B (koraci 13–14), a na T3 zaštita prioritetne zone (korak 16). Svaki od ta dva
  odvojena skupa ima 187 požara.
- Na početnim stanjima iz FEDS-a ocijenjeno je 46 požara iz skupa TRAIN 2018–19,
  7 iz VALIDATION 2023 i 19 iz TEST 2024 (koraci 17–19). Zaključani hibrid A nije dodatno treniran.

## 1. Plan i freeze (ADR-071, ADR-072)

- **Ciljevi:**
  - C1: osnova (B=2) naspram `downwind` i najboljeg fiksnog sektora;
  - C2: fine-tune na B=1 i B=4 naspram osnove;
  - C2k: fine-tune naspram kontrole iste dužine na B=2;
  - C3: sigurnost kao uslov neinferiornosti.
- **Statistika:** 6 primarnih testova, upareni sign-flip po požarima, Holm, dvonivojski
  bootstrap. „Pomaže“ znači p < 0,05 poslije Holma, prosjek ≥ 1 pp i donja granica > 0.
- **Uzorak.** Svaka varijanta širenja morala je bez intervencije zahvatiti barem 500 novih
  ćelija. Požar ulazi u analizu ako je barem jedna varijanta prošla taj prag.
  - Za trening (72000–72199) ostalo je 119 od 134 požara, ukupno 376 slučajeva.
  - Za test (73000–73099) ostalo je 56 od 65 požara, ukupno 95 slučajeva.
  - [Zapis uzorka](../../reports/synthetic/task-051-budget-learning-v1.json) navodi prihvaćene
    slučajeve i isključene varijante za `TASK051-train` i `TASK051-eval`.
- **Učenik v1:** MaskablePPO s `common_control_rl.PPO_SETTINGS` (lr 1e-4, batch 16, 2 epohe,
  clip 0,1, ent 0,001), 20.000 odluka osnova i 5.000 fine-tune, 10 seedova.
- **Timing pilot:** 0,73 s po odluci, procjena ~35 h.

## 2. Review prije treninga (2026-12-08)

Pronađeno prije bilo kakvog dugog runa; svako je potvrđeno testom koji je prvo padao:
1. **Neseedan fine-tune:** `set_random_seed` je zvan prije `set_env`, pa SB3 nije seedao novo
   okruženje. Fine-tune i kontrola zato nisu bili reproducibilni.
2. **Memorijska bomba:** `Landscape.log_q_cache` drži ~250 MB po požaru. Uzorak bi imao ~47 GB,
   a svaki radnik ~30 GB RAM-a; računar ima 16 GB. Timing pilot s 1 požarom to nije mogao
   pokazati.
3. **Koordinator je držao cijeli uzorak** (2,3 GB), jer su lokalne reference ostale.
4. Usput: `slope_into` se ne koristi poslije kreiranja i oslobađa se (−476 MB po radniku), uz test
   identičnih epizoda.
5. Dodano: dijagnostika učenja (`progress.csv`), `--only` za podskup poslova, CI lista preskakanja
   za RL testove.

## 3. Provjera učenja v1 — FAIL (ADR-072 dopuna)

- `base-0..2`, 20.000 odluka, ocjena na trening slučajevima 0–119.
- Agent 2,3–2,8%, slučajni izbor 2,6%, `downwind` 3,3%.
- **Optimizer se ne pomjera:** KL ~5·10⁻⁷, clip_fraction 0, entropija 0,93–0,98 uniformne. Isti
  obrazac je bio u arhivskim pilotima (ADR-052/054/056).
- Puni run se zato nije pokrenuo; tako je izbjegnuto ~35 h uzaludnog računanja.

## 4. Podešavanje učenika — NONE (ADR-073)

- **Kandidati** (seed 100, 20.000 odluka; izbor na trening slučajevima 60–119):
  - K1: lr 3e-4, n_steps 128, batch 32, 10 epoha, clip 0,2, ent 0,01;
  - K2: K1 s lr 1e-3;
  - K3: K1 s n_steps 256, batch 64, ent 0.
- **Rezultat:** optimizer sada radi (KL 0,003–0,018, entropija 0,22–0,60), ali deterministički
  saved je 2,4–2,6%, ispod slučajnog izbora (3,1%) i `downwind` (3,0%). Ishod je NONE.
- **Nekorišteno dalje:** K2 i K3. K1 je kasnije uzet kao osnova za v2.

## 5. Dijagnoza (TASK_051_DIAGNOSIS)

- Na 120 trening slučajeva s ručnim ekipama:
  - ekipe grade medijan **4 ćelije linije** po epizodi, naspram rasta od 1.386 ćelija (~0,3%);
  - ekipe se povlače 54–101 puta po epizodi;
  - medijan spašenog je 0,0%.
- Varijante istog požara imaju identično prvo opažanje, a korelacija vrijednosti sektora između
  varijanti je 0,03. Dobar izbor zato određuje neopaženi seed širenja.
- Agent je naučio najbolji fiksni sektor (K3 je 100% isto što i `sector4`). Ono što izgleda kao
  „slučajni je bolji“ je šum podskupa.
- **Lekcija o alatu:** kNN s mnogo nevažnih vrijednosti potcjenjuje naučivost (test na sintetičkoj
  tablici), pa je za provjeru signala dodan ridge.

## 6. Provjera signala (ADR-074)

- Bez učenja: S0 (ručna ekipa, standoff 4), S1 (buldožer, 4), S2 (buldožer, 7).
- Mjereno je:
  - U1: uticaj;
  - U2: naučivost prve i druge odluke, leave-fire-out kNN i ridge, naspram najboljeg fiksnog;
  - U3: zavisnost od budžeta, samo prijava.

| | S0 | S1 | S2 |
|---|---:|---:|---:|
| U1 medijan najboljeg izbora | 4,2% | 29,2% | 26,8% |
| U2 druga odluka (kNN / ridge) | +0,6 / −0,5 pp | +3,0 / +2,9 pp | +3,0 / +2,0 pp |
| prolazi | ne | da | **da (izabrano)** |

- **Prva odluka** ni u jednoj postavci nema naučivu prednost.
- **U3 = 0:** isto pravilo je najbolje na B=2 i B=4. Ovo je bio rani znak da C2 vjerovatno neće
  proći.
- **Nekorišteno dalje:** S1. Prošao je, ali S2 ima stabilniji signal (donja granica +1,2 naspram
  +0,2 pp).

## 7. v2 — FAIL, agent na nivou `downwind` (ADR-075)

- S2 s učenikom K1, 20.000 odluka.
- Agent 13,2–14,0%, `downwind` 13,97%, slučajni 7,4%. Prvi put agent jasno uči (+6 pp iznad
  slučajnog), ali prerano zaključi (entropija 0,07–0,22).
- Tačka povratka: tag `task051-v2-downwind-level` i backup
  (vidi [TASK_051_RESTORE_V2](TASK_051_RESTORE_V2.md)).

## 8. v3 — PASS na trening požarima (ADR-076)

- K1e (= K1 s `ent_coef` 0,03), 60.000 odluka, checkpoint svakih 10.240 odluka (`train_chunked`;
  test pokazuje da je bez prekida isto kao jedan `learn`).
- Agenti 15,6–15,7% naspram `downwind` 13,97%, što je +1,6 do +1,8 pp; prolaze 3 od 3.
- Tag `task051-v3-beats-downwind`.

## 9. Puni run v3 i test — konačni rezultat (ADR-077)

- **Run:** 164/164 poslova, ~33 h (10.12. 12:08 do 11.12. 20:51), u korisnikovom terminalu.
  Nijedan posao nije morao nastaviti od checkpointa.
- Svih šest primarnih testova obuhvatilo je istih 56 požara (95 slučajeva).

| Test | Rezultat | Prolazi |
|---|---|:---:|
| C1 osnova − `downwind`, B=2 | −1,65 pp [−4,8; +1,2], medijan +0,37 pp, 31/25 požara | ne |
| C2 ft1 − osnova / ft4 − osnova | +0,10 / +0,38 pp | ne |
| C2k ft1 − kontrola / ft4 − kontrola | +0,58 / +0,95 pp (Holm 0,37) | ne |
| C3 sigurnost | 0 izgubljenih, bliski susreti +0,03 do +0,05 po epizodi | **da** |

- **Validacija naspram testa:** +1,7 pp na trening požarima, a −1,65 pp na novim. Prednost se nije
  prenijela.
- **Modeli (lokalno, nisu u gitu):** `.local/task-051/run-3/checkpoints/` sadrži 40 zip fajlova
  (10 × base, ft1, ft4 i control) sa sha256 u `jobs/*.json`. Kopija s `MANIFEST.sha256` je u
  `.local/backups/task-051-v3-full-run-models/` (2026-12-12).

## 10. Analiza gubitaka (opisno, TASK_051_LOSS_ANALYSIS)

- 5 požara nosi 58% gubitaka. To su požari gdje `downwind` spasi ≥ 30%; agent tu gubi na svih 9.
  Gdje `downwind` spasi < 5%, agent je bolji na 16 od 20.
- Agent u 75% slučajeva šalje prvu jedinicu drugdje, najčešće u susjedni sektor (139 od 202),
  iako prva odluka nema naučivu prednost (ADR-074).
- **B=4 (opisno):** +0,19 pp za osnovu i +0,57 pp za ft4, oba bez značajnosti. Agent je „barem
  jednako dobar“.
- **Korištenje budžeta:** B4 − B1 je +5,4 pp za agenta naspram +3,9 pp za `downwind`.
- Najgori požari nisu posebni po vidljivim osobinama (vjetar, front, gorivo).

## 12. TASK-057 faza 1 — preregistracija A i B i test skup T2 (ADR-079)

- **Plan prije podataka:**
  - hibrid A: `downwind` u 0 h, pa v3 osnovni agent;
  - B: isti hibrid, v3 modeli dodatno trenirani samo na odlukama od 12 h, uz wrapper
    `FirstDecisionByRule`, 10.000 odluka i K1e.
- **Testovi i mjera:** primarno je A i B − `downwind` na B=2 i B=4, Holm preko 4.
  - Mjera je prosjek. Medijan, pobjede i sign test se uvijek prijavljuju (odluka korisnika).
  - Na B=1 je hibrid isto što i `downwind`, pa B=1 služi samo kao provjera ispravnosti.
- **T2:** 187 požara i 328 slučajeva (seedovi 76000–76325, 46 požara s jednom varijantom).
  - Kod odbija sve ranije opsege seedova; hashovi su u manifestu.
- **Prekid:** prvu gradnju T2 je Claude Code ugasio zbog malo RAM-a (koordinator drži ~2,3 GB
  slučajeva). Ponovljena je iz korisnikovog terminala (~38 min, duže od procjene od ~15 min).
- **Promjena prema prijedlogu iz plana, prije podataka:** checkpoint za B svakih 2.560 umjesto
  10.240 odluka, jer bi 10.240 > 10.000 dalo nula checkpointa.
- **Novi kod:** `hybrid.py`, `run_task057_hybrid.py` i `train_chunked(model=...)` za nastavak
  učitanog modela.

## 13. TASK-057 faza 2a — hibrid A na T2 (dopuna ADR-079)

- **Run:** 57 poslova za 3,6 h iz korisnikovog terminala. Radnici su držali ~1,9 GB svaki, a
  slobodno je ostalo ~2,7 GB; bez prekida.
- **Provjera B=1:** hibrid je identičan `downwind` na svih 328 slučajeva, pa kod radi kako je
  zamišljeno.
- **Negativno (primarno):** A ne prolazi prag ni na B=2 (+0,89 pp, CI [−0,09; +1,83], p 0,047, 4p
  0,19) ni na B=4 (+0,60 pp). Prosjek je ispod 1 pp, a donja granica ispod 0.
- **Pozitivno (opisno, nije test):**
  - prvi put je na novom test skupu politika s agentom iznad `downwind` na svih 10 seedova;
  - hibrid je bolji na 108 (B=2) i 117 (B=4) od 187 požara, a lošiji na 66;
  - medijan je +0,40 i +0,71 pp;
  - sigurnost je jednaka pravilu.
- **Šta to znači:** uklanjanje prve odluke iz ruku agenta je pretvorilo −1,65 pp (ADR-077, drugi
  test skup) u mali, dosljedan plus. To potvrđuje analizu gubitaka, ali efekat je ispod
  preregistrovanog praga.

## 14. TASK-057 faza 2b — dotrening B i konačni rezultat (ADR-080)

- **Run:** 10 dotreninga (10.112 odluka svaki) i 30 ocjena za 8,5 h, bez prekida i bez nastavka od
  checkpointa. Provjera B=1 prolazi i za B.
- **Trening:** optimizer se pomjerao (KL ~0,012), a povrat od 12 h na TRAIN požarima je porastao
  kod 8 od 10 seedova (~13,1% → ~14,4%).
- **Negativno (primarno):**
  - B − `downwind` je +0,64 pp (B=2) i +0,19 pp (B=4);
  - konačni Holm preko 4: nijedan test (A ni B) ne prolazi;
  - B − A je −0,25 i −0,41 pp, pa dotrening ne pomaže; dobitak na trening požarima se opet ne
    prenosi na nove (kao ADR-077).
- **Pozitivno (opisno):**
  - sve četiri varijante su bolje od `downwind` na 57–63% od 187 požara, s pozitivnim medijanom;
  - sigurnost je jednaka;
  - prepuštanje prve odluke pravilu je pretvorilo −1,65 pp u +0,89 pp.
- **Lekcija:** jedini korisni zahvat je bio strukturni (ko donosi prvu odluku), a ne više treninga.
  Efekat od ~0,5–0,9 pp je stvaran po broju pobjeda, ali ispod praga od 1 pp koji je tim zadao.

## 15. Faza 3 i usklađivanje s početnim planom (2026-12-13/14)

- **Urađeno:** [završni izvještaj](FINAL_REPORT_SYNTHETIC.md), 6 grafikona i poster;
  [preostali posao](PROJECT_REMAINING_WORK.md) (MD i PDF).
- **Provjera prema [protokolu](PROTOCOL.md):** RQ-001 / H1 je odgovoreno u simulatoru, a svako
  odstupanje (platforma, budžeti {1, 2, 4}) ima ADR. **Negativno za plan:** RQ-002 / H2
  (TASK-007) je u planu od 2026-12-06 bio stavka „oko 1 dan", ali nije ušao u faze ADR-078 i
  izvještaj ga nije spominjao. Sada je zapisan kao otvoren, uz opcije i razloge.
- **Merge:** uz Harunovu dozvolu lanac #30 → #34 je spojen u `main` redom, merge commitom.
- **Lekcija:** kad se pravi novi plan faza, treba provjeriti da pokriva sva pitanja iz protokola
  ili izričito zapisati koje ne pokriva.

## 16. TASK-007 — prioritetna područja, RQ-002 / H2 (ADR-081, ADR-082, 2026-12-14/15)

- **Ideja:** zona na putu vatre koja vrijedi više (maska vrijednosti, ne gorivo), agent vidi gdje
  je, a novi ulazi kreću od nule pa je start tačno v3. P (težina 10) naspram K (težina 1), 10 seedova,
  test na novom T3 (187 požara). Parametre (težina, prag 3 pp, zona, budžeti) je izabrao korisnik
  prije podataka.
- **Pozitivno (primarno):** H2 podržana na B=2 i B=4: P gubi 4,0 pp manje zone od K (Holm p 0,0002),
  kod svih 10 seedova, bez mjerljive cijene u ukupnoj šteti. Prvi preregistrovani pozitivan RL
  nalaz projekta.
- **Negativno / ograda:** pravilo `toward_zone` čuva zonu ~12 pp više od P (i bolje je na
  ponderisanoj mjeri); medijan efekta je ~1 pp; zona je sintetička.
- **Lekcija:** kad cilj eksplicitno nosi signal (težina u nagradi + informacija u opažanju), RL ga
  uči; i ovdje je jednostavno pravilo koje direktno cilja taj signal jače.

## 17. TASK-052 — faza 4, stvarni FEDS TRAIN požari (ADR-083, 2026-12-15/16)

- Plan (D1–D7) zamrznut prije mjerenja: cijeli raster 256×256, vjetar 0,10, 2 varijante, filter 500
  ćelija, kapija D6. 26 testova prije koda.
- Priprema: 98/98 požara učitano; filter prolazi 46 požara (81 varijanta); urbani podskup 3 požara.
- Ocjena (52 min): kapija D6 prolazi. A − `downwind` na B=2 +0,07 pp [−0,48; +0,71]; B=1 identitet
  tačan; 0 nedozvoljenih akcija, 0 izgubljenih jedinica; sigurnost jednaka. Spašeni udio je mali za
  sve politike (~2 %), pa su razlike male.
- Sljedeće: ADR-084 (plan za VALIDATION 2023), uz odluku korisnika.

## 18. TASK-052 — faza 5, VALIDATION 2023 jednom (ADR-084, 2026-12-17)

- Plan prije podataka: „nije lošiji" u granici 2 pp, pa „bolji" samo uz test; test od 5 požara.
- LANDFIRE servis LF2022 je ukinut; korišteni su provjereni folderi ranije gradnje (gorivo i teren
  20/20 po hashu, maske identične po sadržaju).
- Filter prolazi 7 od 20 požara. Presuda `not_worse`: A − `downwind` B=2 −0,16 pp [−0,67; +0,14];
  sigurnost jednaka; spašeni udio vrlo mali (~0,3–0,5 %).

## 19. TASK-052 — faza 6, TEST 2024 jednom (ADR-085, 2026-12-17)

- Plan i config zamrznuti prije ijednog podatka iz 2024 (sha256 `843e73ec…`): odluka kao ADR-084,
  kohorta po istim pravilima bez gornje granice, kapija ponovljivosti na 2023.
- Gorivo LF2023 (karta prije požara); LF2024 bi vjerovatno sadržao same požare iz 2024 → curenje
  informacije. LF2022 više ne postoji. Izdanje goriva se zato razlikuje od TRAIN i VALIDATION.
- Brava `wildfire_rl.test_gate`: TEST se otvara samo uz zakucani sha256 plana, u svakom koraku lanca.
- FPA-FOD servis vraća HTTP 500 povremeno, i uvijek na `resultOffset` + `orderByFields`; graditelj
  zato čita jednu stranu, provjerava broj zapisa (`returnCountOnly`) i ponavlja isti upit do 6 puta.
- Kapija ponovljivosti 2023 prošla (56 redova, 20 epizoda tačno). Kohorta 2024: 109 → 40 požara; 39
  staje u mapu; 19 prolazi filter.
- Rezultat: `not_worse`; A − `downwind` B=2 +0,40 pp [−0,11; +0,98], 10 boljih / 4 gora / 5 istih;
  A 2,03 % spašenog naspram najboljeg pravila 1,74 %. „Bolji" se ne tvrdi (p 0,14).
- Lekcija: `.venv` nema `requests` (LANDFIRE preuzimanje ide iz `data-venv`); brava mora proći kroz
  svaki ponovljeni split-check (`build_real_episode`), inače ispravno odbije i TEST pod planom.
- **Završno:** [završni izvještaj](FINAL_REPORT.md) za cijeli projekat i A0
  [poster](../../reports/figures/final-poster.html) s mapom koraka (fig0) i rezultatima stvarnih požara.
- **Lekcija za prikaz:** prvi nacrt postera je kao pitanje naveo „mogu li buldožeri bolje od pravila“; glavno pitanje projekta od 2026-10-28 (README, PROTOCOL) je prilagodba **budžetima intervencija** (RQ-001) i prioritetna područja (RQ-002). Ispravljeno, a interni nazivi (v3, hibrid A, T2, `downwind`) su na posterima zamijenjeni jednostavnim.

## Bugovi, prekidi i infrastruktura

| Događaj | Uzrok | Posljedica i rješenje |
|---|---|---|
| Uzorak bi imao ~47 GB | keš širenja u svakom požaru | `release_caches`, test identičnih epizoda |
| Koordinator 2,3 GB | lokalne reference | ispravljeno, uzorak po dijelovima |
| Run provjere v1 ugašen (2×) | Claude Code gasi pozadinske procese pri malo RAM-a | dugi runovi idu iz korisnikovog terminala |
| Podešavanje ugašeno na 8.300 od 20.000 odluka | isto | ponovljeno iz korisnikovog terminala |
| Ocjena v3 ugašena, a drugi korak se nije pokrenuo | isto, plus komanda nije poslana | ponovljeno ručno |
| CI pao 3× | novi RL testovi nisu bili na listi preskakanja | lista dopunjena |

## Šta se koristi, a šta ne

- **Koristi se kao zaključak:** ADR-077 (test na 56 požara), dijagnoza, provjera signala, analiza
  gubitaka (opisno).
- **Koristi se kao zaključak (TASK-057):** ADR-080 (A i B na T2, 187 požara), uz opisne mjere
  (broj pobjeda, medijan).
- **Prioritetna zona (TASK-007).** Za poređenje P i K korišten je T3 (187 požara, 321 slučaj,
  ADR-082).
- **Ne koristi se dalje:** B modeli (`.local/task-057/run-1/checkpoints/seed*-B.zip`), jer B nije
  bolji od A; ostaju za historiju.
- **Koristi se kao osnova za dalje:** v3 modeli (`run-3`), opcije okruženja (`crew`, `standoff`,
  `trend_features`), alati (`signal_check`, `task051_learncheck`, `task051_diagnose`,
  `task051_eval_actions`).
- **Ne koristi se, ostaje za historiju:**
  - v1 i podešavanje (K2, K3), S1, v2 modeli (tačka povratka);
  - kNN kao jedini alat naučivosti;
  - oracle iz ADR-067, koji se u v2/v3 ne pokreće jer ne zna buldožere.
- **Odbačene ideje** (s razlogom):
  - izbacivanje loših požara poslije rezultata: pristrasno;
  - promjena prosjeka u medijan poslije rezultata: biranje mjere;
  - testiranje na pravim VALIDATION/TEST podacima „da vidimo“: troši jednokratne skupove.

## Lekcije za buduće radove

1. **Provjera signala prije treninga** (U1/U2) bi odmah otkrila da s ručnim ekipama nema šta da
   se nauči.
2. **Odvojen test je presudan:** in-sample prednost (+1,7 pp) nije preživjela.
3. **Prva odluka bez informacije** (sat 0) se ne može naučiti bolje od pravila. Agent je ipak
   „preuči“ i tu gubi.
4. **Dugi runovi na laptopu:** pokretati iz vlastitog terminala, s checkpointima i uz praćenje
   memorije.
5. **Mjeru i pragove odrediti unaprijed.** Robusnije mjere (medijan, broj pobjeda) mogu biti
   primarne, ali samo ako su zapisane prije testa (ADR-078).

6. **Struktura prije treninga (TASK-057):** kad je prva, nenaučiva odluka vraćena pravilu, isti
   modeli su s −1,65 pp prešli na +0,89 pp. Dodatni trening (B) nije dodao ništa.
7. **Mali, dosljedan efekat nije isto što i prolaz praga:** 58–63% pobjeda i svih 10 seedova iznad
   `downwind`, ali prosjek je ispod 1 pp. Oboje se prijavljuje, a odluka ide po unaprijed zapisanoj
   mjeri.