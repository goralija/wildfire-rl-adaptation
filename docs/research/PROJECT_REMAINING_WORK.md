---
type: Research Note
title: "Šta je ostalo do kraja projekta i od čega zavisi (stanje 2026-12-13, poslije faze 3)"
description: "Pregled početnog plana (RQ-001/H1, RQ-002/H2, podjela stvarnih podataka), šta je urađeno, koje odgovore imamo, šta je ostalo (faze 4–6, TASK-007, TASK-056, administracija) i od koje odluke zavisi svaka stavka. Uključuje objašnjenje zašto prioritetna područja (TASK-007) nisu rađena i opcije za njih."
status: historical
sources:
  - resource: /docs/research/PROTOCOL.md
  - resource: /docs/research/ROADMAP_AFTER_TASK051.md
  - resource: /docs/research/FINAL_REPORT_SYNTHETIC.md
  - resource: /docs/research/TASK_051_HISTORY.md
  - resource: /docs/specs/DECISION_RECORDS.md
  - resource: /docs/BACKLOG.md
  - resource: /docs/research/CA_CONTROL_PARITY.md
---
# Šta je ostalo do kraja projekta i od čega zavisi

**Historijski pregled.** Faze 4–6 su završene. Aktuelno stanje je u
[STATUS](../STATUS.md), a rezultati u [završnom izvještaju](FINAL_REPORT.md).

Stanje: 2026-12-13, poslije faze 3 (ADR-078 plan); dopunjeno 2026-12-14 (merge, detaljan plan) i
2026-12-15 (TASK-007 urađen, ADR-082). Tačka 5 ispod je historija odluke. PDF verzija:
`reports/figures/project-remaining-work.pdf`.

## 1. Početni plan u jednoj rečenici po stavci

Iz [protokola](PROTOCOL.md):

- **RQ-001 / H1:** Može li prilagodba (fine-tuning) unaprijed treniranog MaskablePPO agenta za
  različite budžete smanjiti opožarenu površinu u odnosu na zamrznuti model i heuristike, pri
  istim scenarijima, budžetima i informacijama? H1: prilagođeni agent smanjuje štetu kroz više
  budžeta.
- **RQ-002 / H2:** Kako se mijenja kompromis ukupne štete i zaštite prioritetnih područja?
  H2: prioritetna adaptacija smanjuje prioritetne gubitke, uz moguće povećanje ukupne štete.
- **Podaci:** razvoj na sintetičkim požarima; stvarni FEDS požari podijeljeni na TRAIN
  (2018–2019), VALIDATION (2023) i TEST (2024). VALIDATION i TEST se koriste po jednom, po
  unaprijed zapisanom planu.
- **Da, početni plan predviđa stvarne požare.** Plan ADR-078 ih stavlja u faze 4–6, ali tek kad
  sintetički rezultat to opravda ili tim izričito odluči (vidi tačku 4).

## 2. Šta je urađeno

| Dio | Stanje | Gdje |
| --- | --- | --- |
| Simulator i platforma (`dispatch`, CA) | gotovo | ADR-065–070 |
| TASK-051: učenje po budžetu (v1 → v3), test na 56 požara | gotovo, glavna korist nije pokazana | ADR-071–077 |
| Faza 1: preregistracija A i B, test skup T2 (187 požara) | gotovo | ADR-079 |
| Faza 2a: hibrid A (pravilo na 0 h, pa v3 model) | gotovo, prag nije prođen | ADR-079 dodatak |
| Faza 2b: dotrening B | gotovo, prag nije prođen; B ne dodaje ništa na A | ADR-080 |
| Faza 3: izvještaj, 6 grafikona, poster | gotovo, čeka pregled tima | [izvještaj](FINAL_REPORT_SYNTHETIC.md), `reports/figures/` |

## 3. Odgovori na pitanja projekta

| Pitanje | Odgovor sada | Ograda |
| --- | --- | --- |
| RQ-001 / H1 (fine-tuning po budžetu) | **U simulatoru nije potvrđena.** Nijedan od 4 primarna testa na T2 ne prolazi (A: +0,89 / +0,60 pp; B: +0,64 / +0,19 pp prema `downwind`, Holm p ≥ 0,19). Opisno: A i B su bolji od `downwind` na 57–63% požara. | Samo sintetički simulator. Na stvarnim požarima nije provjereno. |
| RQ-002 / H2 (prioritetna područja) | **Podržana u simulatoru** (ADR-082, 2026-12-15): agent dotreniran s težinom zone gubi ~4 pp manje zone od kontrole na B=2 i B=4 (Holm p 0,0002), bez mjerljive cijene u ukupnoj šteti. Pravilo `toward_zone` čuva zonu ~12 pp više od agenta. | Sintetička zona (maska vrijednosti), jedna težina, samo simulator. |

## 4. Šta je ostalo i od čega zavisi

| # | Stavka | Zavisi od | Procjena | Ko |
| --- | --- | --- | --- | --- |
| 1 | Pregled izvještaja i postera | ništa; može odmah | sat–dva | tim |
| 2 | **Odluka o fazi 4** (stvarni TRAIN požari, TASK-052) | Prag iz ADR-079 nije prođen, pa faza 4 traži **izričitu odluku tima s zapisanim razlogom** (npr. profesor, rad). Bez nje se projekat zaključuje sintetičkim nalazom. | odluka | tim |
| 3 | Faza 4: adapter FEDS → `LineCase`, pokretanje politike i pravila na TRAIN 2018–2019 | odluka iz #2; ulazi su preuzeti (TASK-056 preflight) | ~1–2 dana | tim + agent |
| 4 | Faza 5: VALIDATION 2023, jednom | Faza 4 radi tehnički ispravno **i** pokazuje rezultat koji opravdava trošenje VALIDATION skupa; preregistracija prije pokretanja | ~1 dan | tim |
| 5 | Faza 6: TEST 2024, jednom, na kraju | Faza 5 zapisana; tim odluči da ide na konačni test | ~0,5 dana | tim |
| 6 | TASK-007 (RQ-002 / H2, prioritetna područja) | **urađeno 2026-12-15** (ADR-081/082, PR #35) | — | — |
| 7 | TASK-056 (CA naspram SimFire-a) | opciono, nezavisno; odluka tima | ~1 dan | tim |
| 8 | Merge PR-ova #30 → #31 → #32 → #33 → #34 | **urađeno 2026-12-14** uz Harunovu dozvolu (redom, merge commit) | — | — |
| 9 | Google dokument uskladiti sa završnim stanjem repozitorija | izvještaj (#1) i odluke #2 i #6 | nekoliko sati | tim |
| 10 | Čišćenje `.local/` (modeli, backupi) | poslije merge-a; checkpoints i sha256 ostaju zapisani u `jobs/*.json` | sat | tim |
| 11 | Priprema za usmeni ispit / odbranu | izvještaj i poster | — | tim |

**Redoslijed zavisnosti:** #2 → #3 → #4 → #5 su strogo jedan za drugim (gate). #6 i #7 ne
zavise od faza 4–6 i mogu ići paralelno. #9 ide na kraju, kad su odluke donesene.

### Definicija „projekat je gotov" (dogovor tima, 2026-12-06)

| Uslov | Stanje |
| --- | --- |
| 1. Preregistrovan odgovor na pitanje o fine-tuningu | ✅ (ADR-077, ADR-079, ADR-080) |
| 2. Provjera na stvarnim TRAIN početcima | ❌ zavisi od odluke #2 (TASK-052) |
| 3. Poster i grafikoni | ✅ čeka pregled tima |
| 4. Repozitorij i Google dokument opisuju završno stanje | repozitorij ✅, Google dokument ⚠️ |

## 5. Prioritetna područja (TASK-007, RQ-002 / H2): zašto nisu rađena i kakav je plan

### Zašto nisu rađena

1. **Od početka su bila druga po redu.** U planu je TASK-007 bio „P1 nakon minimuma"
   (AC-008, FR-008: ablacija težine prioriteta, ukupna naspram prioritetne štete, 4–8 h plus
   računanje). Glavni minimum je bio RQ-001.
2. **Novembar 2026: izbačeno zbog vremena.** Backlog od 2026-11-04: „nije rađeno, ablacija
   prioritetnih područja (prvo izbačeno zbog vremena)".
3. **Blokada P-11 (ADR-063).** U izvornom CA urbano gorivo 91 gori s težinom ×50, ali most za
   zajedničku kontrolu ga je pretvarao u negorivo 99. Zaštita prioriteta se kroz most nije mogla
   ni izmjeriti. TASK-007 je zapisan kao „blokirano P-11; prvo jedno pravilo za gorivo 91".
4. **ADR-065: P-11 je odblokiran, ali je ostao preduslov.** Na rast požara nema uticaja (0%),
   ali je i dalje definicijski preduslov za TASK-007. Zadatak je zatim čekao TASK-050 (izbor
   platforme), pa TASK-051 (glavno pitanje).
5. **Trenutna platforma praktično nema prioritetnog signala.** Nagrada i ocjena u
   `DispatchLineEnv` nemaju težina. Sintetički požari imaju oko 0,1% urbanih ćelija. Primjeri:
   seed 72001 ima 76 urbanih ćelija, od kojih 15 izgori bez intervencije (od 1894 novih);
   seedovi 72002 i 72003 nemaju nijednu; 72004 ima 35, a nijedna ne izgori. Ablacija težine na
   takvim požarima bi mjerila šum.

### Šta već postoji u kodu

- `synthetic_ca.damage_weights(landscape, urban_weight)` i maska `landscape.urban`.
- `ca_phase_b` već izvještava `noop_urban_cells` i `agent_urban_cells`.

### Opcije (odluka tima)

**Opcija A: mali preregistrovani eksperiment (~1 dan rada plus računanje).**

1. ADR i zamrznuti config **prije** mjerenja: definicija prioritetne zone, mjera, statistika,
   prag.
2. Prioritetna zona: sintetička maska (npr. blok ćelija na putu požara niz vjetar, na unaprijed
   zadanoj udaljenosti od početka), postavljena determinističkim pravilom iz seeda, ne ručno.
3. Ponderisana nagrada (`urban_weight` npr. ∈ {1, 10, 50}); dotrening v3 modela ili samo
   procjena pravila i modela s različitim težinama.
4. Mjere: ukupna izgorjela površina i izgorjele prioritetne ćelije, obje uparene po požaru, uz
   iste testove kao ADR-079.
5. Ocjena na novom skupu T3 (seedovi od 77000, sol TASK057-test3), da T2 ostane netaknut.

Ova opcija daje odgovor na H2 u simulatoru, ali na izmišljenoj prioritetnoj zoni, ne na stvarnim
naseljima.

**Opcija B: zapisati da RQ-002 nije adresirano.** Dodaje se ADR s razlozima (tačke 1–5 gore) i
ograda u izvještaju i na posteru. Bez računanja.

Bez odluke tima ništa od ovoga ne počinje.

## 6. Detaljan plan izvođenja (dopuna 2026-12-14)

### Pravila za stvarne skupove

| Skup | Požara | Koliko puta | Ranija upotreba |
| --- | --- | --- | --- |
| TRAIN 2018–2019 | 98 | koliko god puta (razvoj) | stage 2, SimFire (ADR-032); u `dispatch` nije korišten |
| VALIDATION 2023 | 20 | jednom po studiji, po preregistraciji | jednom u SimFire studiji (ADR-031/032) |
| TEST 2024 | još nije izgrađen | jednom, na kraju | nikad otvoren; ulazi nisu preuzeti |

„Jedan pogled" znači da se sve mjere zapišu prije pokretanja, ne da se smije mjeriti samo jedna
stvar. Prioritetni gubici (stvarno gorivo 91) mogu biti sekundarna, opisna mjera u istom
pokretanju. Na stvarnim podacima se ne trenira; pokreće se hibrid A i `downwind`.

### TASK-007 korak po korak (ako tim izabere opciju A)

| # | Korak | Rad / računanje |
| --- | --- | --- |
| 1 | ADR-081 + zamrznuti config: zona, težine (npr. 1 / 10 / 50), mjere (ukupna i prioritetna šteta), statistika, prag, skup T3 | ~2 h |
| 2 | Testovi prije koda: zona deterministička iz seeda; s težinom 1 nagrada bit po bit ista kao danas; tačne ponderisane mjere | ~1,5 h |
| 3 | Kod: generator zone, ponderisana nagrada isključena po defaultu, mjere, runner | ~2–3 h |
| 4 | Izgradnja T3 (187 požara) iz korisnikovog terminala | ~40 min računanja |
| 5 | Mjerenje: minimalno (postojeće politike + pravilo svjesno zone, ~2–3 h) ili puno (dotrening s težinom, 10 seedova, ~8–10 h) | računanje |
| 6 | Analiza, grafikon kompromisa, ADR, izvještaj i poster | ~2 h |

Samo puna verzija je pravi test H2 (adaptacija agenta na prioritet). Ništa od ovoga ne mijenja
dosadašnje rezultate: opcija je isključena po defaultu, T2 se ne dira, a zaključak o H1 ostaje.

Mogući zaključci: (a) ponderisani agent bolje čuva zonu uz malu cijenu u ukupnoj šteti, pa je H2
potvrđena u simulatoru; (b) nema razlike, pa H2 nije potvrđena; (c) pravilo svjesno zone je
jednako dobro ili bolje, kao kod H1.

### Faze 4–6

| Faza | Glavni posao | Računanje | Rizik |
| --- | --- | --- | --- |
| 4 | ADR; adapter `EpisodeSpec` → `LineCase` (`synthetic_real_cases.py` već gradi stvarne epizode); isječak 128×128 naspram mape 256×256 za v3; filter ≥ 500 ćelija | ~1–2 h, može više puta | broj upotrebljivih požara nepoznat; prenos opažanja |
| 5 | preregistracija, jedno pokretanje | < 1 h | 20 požara, široki intervali |
| 6 | izgradnja ulaza za 2024, preregistracija, jedno pokretanje | < 1 h (+ ~pola dana izgradnje) | — |

Očekivanje: isti obrazac kao na T2 i u SimFire studiji (hibrid blizu `downwind`, bez dokazive
razlike). Vrijednost je u uslovu 2 definicije „gotovo" i u tehničkoj provjeri prenosa na stvarne
mape i vrijeme. Širenje vatre je i dalje naš simulator.

### Raspored (računanje jedno po jedno)

| Dan | Rad | Računanje (korisnikov terminal) |
| --- | --- | --- |
| 0 | odluke tima | — |
| 1 | TASK-007 koraci 1–3 | T3 + mjerenje preko noći |
| 2 | TASK-007 analiza; faza 4 ADR i adapter | — |
| 3 | završetak adaptera | faza 4 na TRAIN-u |
| 3–4 | izvještaj faze 4, odluka, preregistracija VALIDATION | VALIDATION jednom |
| 4–5 | ulazi i preregistracija TEST 2024 | TEST jednom |
| 5–6 | izvještaj, poster, Google dokument | — |

Bez faze 4 ostaje ~2 dana (TASK-007 i završetak). Procjene su okvirne.

### Šta je sigurno, a šta nije u gitu

- U gitu (`main` poslije mergea): kod, testovi, ADR-ovi, zamrznuti configi s hashovima, JSON
  rezultati, izvještaj, grafikoni, poster.
- Samo lokalno (`.local/`, disk C:, i backup na istom disku): v3 i B modeli, `sample-train.pkl`,
  T2 pkl, `jobs/*.json`. Preporučena je kopija van računara.

## 7. Šta se ne dira bez nove odluke

- VALIDATION 2023 i TEST 2024 (stvarni FEDS).
- T2 rezultati: mjera se ne mijenja i požari se ne izbacuju.
- PR-ovi #30–#34 se ne zatvaraju i ne merguju (merge radi Harun).
