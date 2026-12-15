---
type: Research Note
title: "Završni izvještaj (sintetički dio): učenje raspoređivanja jedinica, fine-tuning po budžetu, hibrid s pravilom i zaštita prioritetnih područja (TASK-051, TASK-057, TASK-007; ADR-071–082)"
description: "Sinteza TASK-009 za sintetički simulator: pitanje, metoda, svi pokušaji (v1, podešavanje, v2, v3), dijagnoza, provjera signala, test na 56 požara, analiza gubitaka, hibrid A i dotrening B na 187 novih požara, prioritetna zona (RQ-002, TASK-007, ADR-081/082) na T3, grafikoni, ograde i sljedeći koraci. Stvarni VALIDATION i TEST 2024 nisu korišteni."
status: current
sources:
  - resource: /docs/specs/DECISION_RECORDS.md
  - resource: /docs/research/TASK_051_HISTORY.md
  - resource: /docs/research/TASK_051_LOSS_ANALYSIS.md
  - resource: /docs/research/TASK_051_DIAGNOSIS.md
  - resource: /docs/research/ROADMAP_AFTER_TASK051.md
  - resource: /reports/synthetic/task-051-budget-learning-v1.json
  - resource: /reports/synthetic/task-051-signal-check-v1.json
  - resource: /reports/synthetic/task-057-hybrid-A-v1.json
  - resource: /reports/synthetic/task-057-hybrid-B-v1.json
  - resource: /reports/synthetic/task-057-t2-manifest.json
  - resource: /reports/figures/task057-synthesis-data.json
  - resource: /reports/synthetic/task-007-priority-v1.json
  - resource: /reports/synthetic/task-007-t3-manifest.json
---
# Završni izvještaj: sintetički dio

Ovaj izvještaj sažima sav rad od plana TASK-051 (2026-12-07) do rezultata TASK-007 (2026-12-15).
Kanonske odluke su ADR-071 do ADR-082 u [DECISION_RECORDS](../specs/DECISION_RECORDS.md), a
hronologija s tokom odluka je u [historiji](TASK_051_HISTORY.md). Svi brojevi dolaze iz
commitanih izvještaja u `reports/synthetic/`; grafikoni i njihova tabela brojeva su u
`reports/figures/`.

## Glavni nalazi i šta smo postigli

1. **Oba istraživačka pitanja iz protokola imaju preregistrovan odgovor.** Svaki plan, mjera i prag
   su zapisani prije mjerenja (ADR-077, 079–082), a svaki test skup je gledan jednom.
2. **Hipoteza H2 je potvrđena** (RQ-002, prioritetna područja, ADR-082): agent koji zna da je zona
   vrijedna naučio je da je čuva. Na 187 potpuno novih požara gubi **4,0 pp manje prioritetne zone**
   od istog agenta bez te informacije, na oba budžeta (Holm p 0,0002), kod **svih 10 nezavisno
   treniranih agenata**, **bez ikakvog gubitka ukupne spašene površine**. Ovo je preregistrovani
   pozitivan rezultat učenja.
3. **Hibrid agenta i pravila** (prvu jedinicu šalje `downwind`, dalje agent) pretvorio je agenta koji
   je gubio od pravila (−1,65 pp) u politiku koja je **iznad pravila kod svih 10 agenata** i bolja na
   58–63% od 187 novih požara (+0,89 pp na B=2). Prag od 1 pp nije prođen, pa je to opisni nalaz.
4. **Jasno pitanje fine-tuninga po budžetu (H1):** u ovom simulatoru dodatni trening za zadani budžet
   ne donosi dokazivu korist. Negativan odgovor je jednako vrijedan: govori gdje se učenje isplati
   (odluke s informacijom, eksplicitni cilj) a gdje ne.
5. **Sigurnost:** nijedna naučena politika nije izgubila jedinicu, a bliski susreti su svuda unutar
   preregistrovane granice.
6. **Ponovljivost:** kod s testovima napisanim prije koda, zamrznuti configovi s hashovima, manifesti
   test skupova i svi izvještaji su u repozitoriju.

## Sažetak

1. **Pitanje:** može li RL agent (MaskablePPO) koji raspoređuje B buldožera spasiti više od
   jednostavnog pravila `downwind`, i pomaže li dodatni trening za zadani B?
2. **Agent sam ne nadmašuje pravilo na novim požarima.** Na trening požarima je bio +1,7 pp iznad
   `downwind`, a na 56 novih požara **−1,65 pp** (ADR-077). Fine-tuning po budžetu nije pokazan.
3. **Uzrok je prva odluka.** Provjera signala bez učenja (ADR-074) pokazuje da se u 0 h ništa ne
   može naučiti preko pravila, a u 12 h može (+2–3 pp). Agent ipak u 75% slučajeva mijenja prvu
   odluku i tu gubi.
4. **Hibrid** (prvu jedinicu šalje `downwind`, dalje odlučuje isti agent) na 187 potpuno novih
   požara je **+0,89 pp (B=2)** i **+0,60 pp (B=4)** iznad `downwind`. Bolji je na 108 i 117
   požara, a lošiji na 66, i iznad pravila kod svih 10 agenata.
5. **Prag nije prođen.** Ni hibrid ni dotrening ne prolaze preregistrovani prag (prosjek ≥ 1 pp,
   Holm p < 0,05, donja granica > 0). Dodatni trening samo za odluke od 12 h ne dodaje ništa
   (B − A = −0,25 pp).
6. **Sigurnost** je u svim varijantama jednaka pravilu (0 izgubljenih jedinica).
7. **Ograda:** sve važi za sintetički CA simulator sa skriptovanim buldožerima. Stvarni FEDS
   VALIDATION i TEST 2024 nisu korišteni.
8. Tačke 1–7 odgovaraju na RQ-001 / H1 iz [protokola](PROTOCOL.md). **Drugo pitanje (RQ-002 / H2,
   prioritetna područja) je potvrđeno** (odjeljak 10): agent dotreniran s težinom zone gubi ~4 pp
   manje zone, bez gubitka ukupne spašene površine.

## 1. Pitanje i simulator

- **Simulator:** sintetički CA požar na mapi 256×256 s vremenom, gorivom i reljefom
  (`DispatchLineEnv`, platforma `dispatch`, ADR-070). Jedinice putuju, grade liniju i povlače se
  pred vatrom.
- **Odluke:** u 0, 12, 24 i 36 h agent bira „ništa“ ili jedan od 8 sektora oko požara za sljedeću
  jedinicu, dok ima budžeta B ∈ {1, 2, 4}.
- **Mjera uspjeha:** spašeni udio, tj. koliko je manje izgorjelo nego bez intervencije
  (`saved_fraction`, ista nasumičnost kao no-op).
- **Pravila za poređenje:** 8 fiksnih sektora i `downwind` (sektor u koji vjetar nosi vatru).
  `downwind` je bio najbolje pravilo na trening požarima na svim budžetima.
- **Učenik:** MaskablePPO (sb3_contrib), mreža 64×64, 10 nezavisnih seedova po varijanti.

## 2. Metoda

- **Plan prije podataka.** Svaki korak s mjerenjem ima ADR i zamrznuti config prije pokretanja:
  šta se mjeri, na čemu, kojom statistikom i s kojim pragom. Poslije rezultata se mjera ne
  mijenja i požari se ne izbacuju.
- **Podjela podataka:**

  | Uloga | Skup | Korišten za |
  |---|---|---|
  | trening | 134 požara (seedovi 72000–72199, 376 slučajeva) | trening i provjere učenja („validacija“) |
  | test 1 | 56 ocijenjenih požara (73000–73099, 95 slučajeva) | ADR-077, jednom |
  | T2 | 187 požara (76000–76325, 328 slučajeva) | ADR-079/080, jednom |
  | T3 | od seeda 77000 | netaknut (rezerva) |
  | stvarni FEDS VALIDATION, TEST 2024 | — | **nisu korišteni** |

- **Statistika:**
  - razlika po požaru (prosjek varijanti širenja, pa 10 agenata);
  - dvostrani upareni sign-flip test, Holm korekcija preko primarnih testova, dvonivojski
    bootstrap (agent × požar) za 95% interval.
- **„Pomaže“** znači: Holm p < 0,05 **i** prosjek ≥ 1 pp **i** donja granica intervala > 0, uz
  sigurnosni uslov (bliski susreti ne više od +0,25 po epizodi, izgubljene jedinice ne više od
  pravila).
- **Uvijek se prijavljuje**, bez uticaja na odluku: medijan, broj požara bolje/isto/lošije, sign
  test na broju pobjeda, raspon po agentima.

## 3. Put od v1 do v3 (trening požari)

![Put od v1 do hibrida](../../reports/figures/task057-fig1_journey.svg)

| Korak | Postavka | Agent − `downwind` (trening, B=2) | Ishod |
|---|---|---:|---|
| v1 (ADR-072) | ručne ekipe, PPO zadane postavke | −0,87 pp | FAIL: optimizer se ne pomjera |
| podešavanje K1–K3 (ADR-073) | ručne ekipe | −0,53 pp | NONE: uči, ali ne bolje od slučajnog |
| dijagnoza | ručne ekipe | — | ekipe grade ~4 ćelije linije; izbor zavisi od neopaženog seeda |
| v2 (ADR-075) | buldožeri, standoff 7 | −0,36 pp | FAIL: agent na nivou `downwind` |
| v3 (ADR-076) | isto, više istraživanja, 60k odluka | **+1,69 pp** | PASS |

**Provjera signala (ADR-074)** je presudan korak. Bez ikakvog učenja ona mjeri da li se iz
opažanja može izabrati bolje od najboljeg fiksnog pravila:

![Provjera signala](../../reports/figures/task057-fig2_signal_check.svg)

- S ručnim ekipama (S0) nema naučivog dobitka.
- S buldožerima (S1, S2) se može naučiti samo **druga odluka (12 h)**: +2 do +3 pp.
- Prva odluka (0 h) ni u jednoj postavci nema naučiv dobitak.

## 4. Test 1: v3 agent na novim požarima (ADR-077)

| Budžet | Agent | `downwind` | Razlika | 95% interval |
|---|---:|---:|---:|---|
| B=1 | 8,60% | 9,95% | −1,35 pp | [−3,82; +0,94] |
| **B=2 (C1)** | 11,57% | 13,22% | **−1,65 pp** | [−4,80; +1,16] |
| B=4 | 14,01% | 13,82% | +0,19 pp | [−2,30; +2,65] |

- **Prednost se nije prenijela:** +1,7 pp na trening požarima postaje −1,65 pp na novim.
- **Fine-tuning po budžetu (pitanje profesora)** nije pokazan: ni prema osnovnom agentu ni prema
  kontroli iste dužine.

![Fine-tuning](../../reports/figures/task057-fig4_finetune.svg)

## 5. Zašto agent gubi (opisno, analiza gubitaka)

![Gubici po požaru](../../reports/figures/task057-fig5_loss_by_fire.svg)

- **Gdje se gubi:** gubitak nose rijetki požari na kojima `downwind` spasi mnogo (≥ 30%). Na njima
  agent gubi na svih 9, a na požarima gdje `downwind` spasi malo, agent je češće bolji.
- **Zašto:** agent u 75% slučajeva šalje prvu jedinicu drugdje, najčešće u susjedni sektor, iako
  prva odluka nema naučivu prednost.
- **Hibrid (desni panel):** veliki gubici na požarima gdje `downwind` pogađa uglavnom nestaju.

## 6. Hibrid A i dotrening B na T2 (ADR-079, ADR-080)

**Čime smo se vodili.** Dva nalaza su ukazala na isto mjesto:
- provjera signala (odjeljak 3): prva odluka (0 h) nema šta da se nauči preko pravila, a druga
  (12 h) ima +2–3 pp;
- analiza gubitaka (odjeljak 5): agent gubi upravo zato što u 75% slučajeva mijenja prvu odluku.

Zaključak je bio: neka prvu odluku donosi pravilo, a agent samo one gdje ima informaciju. Tim je
to dogovorio kao dvije opcije (ADR-078), preregistrovane zajedno prije ijedne ocjene (ADR-079).

| | Hibrid A | Dotrening B |
|---|---|---|
| **0 h** (prva jedinica) | `downwind` | `downwind` |
| **12, 24, 36 h** | postojeći v3 agent (10 modela iz TASK-051) | isti v3 agent, dodatno treniran |
| **Novi trening** | ne | 10.112 odluka po modelu, samo na trening požarima, samo odluke od 12 h |
| **Ideja** | ukloniti gubitak na prvoj odluci, bez ikakvog treninga | agent u A u 12 h zatiče stanje koje je napravio `downwind`, a ne on; B ga uči baš za tu ulogu |
| **Očekivanje** | bolji od v3 samog | bolji od A |
| **Rezultat (B=2 / B=4)** | **+0,89 / +0,60 pp** iznad `downwind` | **+0,64 / +0,19 pp** iznad `downwind` |
| **Ishod** | najbolji rezultat projekta na novim požarima, ali ispod praga | nije bolji od A (B − A = −0,25 / −0,41 pp); trening se ne prenosi na nove požare |

- **Provjera ispravnosti:** na B=1 jedina jedinica ide u 0 h i šalje je pravilo, pa su A i B tada
  isto što i `downwind`. Mjerenje to potvrđuje na svih 328 slučajeva, za svih 10 modela, pa B=1
  nije test nego dokaz da kod radi kako je zamišljeno. Zato su primarni testovi na B=2 i B=4.
- **Ukratko:** pomogla je podjela posla između pravila i agenta (A), a ne više treninga (B).

| Primarni test (Holm preko 4) | Politika | `downwind` | Razlika | 95% interval | Holm p | Prolazi |
|---|---:|---:|---:|---|---:|:---:|
| A, B=2 | 13,43% | 12,53% | +0,89 pp | [−0,09; +1,83] | 0,19 | ne |
| A, B=4 | 14,98% | 14,38% | +0,60 pp | [−0,36; +1,49] | 0,38 | ne |
| B, B=2 | 13,17% | 12,53% | +0,64 pp | [−0,27; +1,46] | 0,38 | ne |
| B, B=4 | 14,57% | 14,38% | +0,19 pp | [−0,73; +1,03] | 0,65 | ne |

![Testovi po budžetu](../../reports/figures/task057-fig3_tests_by_budget.svg)

**Opisne mjere (zapisane unaprijed; ne odlučuju):**

![Broj pobjeda](../../reports/figures/task057-fig6_wins.svg)

| | A, B=2 | A, B=4 | B, B=2 | B, B=4 |
|---|---:|---:|---:|---:|
| medijan | +0,40 pp | +0,71 pp | +0,70 pp | +0,62 pp |
| bolji / lošiji požari | 108 / 66 | 117 / 66 | 116 / 63 | 106 / 78 |
| sign test (bez korekcije) | 0,002 | 0,0002 | 0,0001 | 0,046 |
| agenti iznad `downwind` | 10 / 10 | 10 / 10 | 10 / 10 | 9 / 10 |

- **Sigurnost:** neinferiorna u sve četiri varijante. Bliski susreti +0,01 do +0,05 po epizodi,
  nijedna izgubljena jedinica.
- **B − A:** −0,25 pp (B=2) i −0,41 pp (B=4). Dotrening je na trening požarima podigao povrat kod
  8 od 10 agenata, ali se to na novim požarima nije prenijelo.

## 7. Šta to znači

1. **Struktura je važnija od količine treninga.** Jedini zahvat koji je pomjerio rezultat na novim
   požarima je strukturni: nenaučiva prva odluka je vraćena pravilu. Isti modeli su tako prešli s
   −1,65 pp na +0,89 pp. Ograda: to su dva različita test skupa, pa je poređenje opisno.
2. **Dodatni trening se ne prenosi.** Dvaput (v3 i B) je trening podigao rezultat na trening
   požarima, a na novim nije. S ovim simulatorom i ovom količinom podataka PPO preuči detalje
   trening požara.
3. **Hibrid je „barem jednako dobar i češće bolji“, ali nije dokazano bolji.** Efekat od ~0,5–0,9
   pp je dosljedan (većina požara, svi agenti), ali ispod praga od 1 pp koji je tim zadao prije
   mjerenja. Po planu se to ne smije prikazati kao prolaz testa.
4. **Budžet pomaže svima:** B4 − B1 je +4,5 pp za `downwind`, +5,1 pp za hibrid A. Fine-tuning za
   određeni budžet ne pomaže.
5. **Za praksu (oprezno):** pravilo `downwind` je jak početni izbor. Učenje ima smisla samo tamo
   gdje odluka ima informaciju (kad se vidi kuda je vatra krenula).
6. **Kad je cilj jasno zadan, agent ga uči (H2).** Kad nagrada kaže šta je vrijedno i agent to vidi
   u opažanju, učenje daje mjerljiv i dosljedan dobitak na novim požarima (odjeljak 10).

## 8. Ograde

- **Simulator:** sintetički CA, ne fizički validiran model. Buldožeri su skriptovani (brzine po
  NWCG tablicama), a ručne ekipe u ovoj postavci gotovo ne djeluju.
- **Učenik:** jedna porodica (MaskablePPO), mreža 64×64, ograničeno računanje (~33 h za v3, ~8,5 h
  za B).
- **Opažanje:** 82 vrijednosti, bez slike vatre; bogatije opažanje nije probano.
- **Test skupovi:** isti generator i populacija kao trening (novi seedovi), pa tvrdnje važe za
  simulator, ne za stvarne požare.
- **Mjera:** spašeni udio bez težina (bez urbanih područja ili vrijednosti imovine).
- **RQ-002 / H2 (odjeljak 10):** zona je sintetička maska vrijednosti na putu vatre, ne naselje;
  jedna težina (10) i jedan učenik. Stvarni požari imaju malo urbanog goriva, pa se rezultat ne
  prenosi direktno na zaštitu naselja.

## 9. Sljedeći koraci (odluka tima)

- **Faza 4 (stvarni FEDS TRAIN požari):** po ADR-078 ide samo ako A ili B prođe prag, ili ako tim
  izričito odluči s razlogom. Prag nije prođen, pa je to odluka tima.
- **Mogući razlozi za fazu 4:**
  - dosljedan opisni dobitak hibrida;
  - pitanje profesora o stvarnim podacima;
  - provjera da li `downwind` ostaje jak i na stvarnim početcima.
- **Ako nema razloga:** projekat se zaključuje ovim sintetičkim nalazom.
- **Ostale ideje** (nisu testirane, svaka traži novi preregistrovani plan, ocjena na T3):
  - učenik koji koristi tablice svih akcija za drugu odluku (provjera signala je tu dala +2 pp);
  - bogatije opažanje.
- **TASK-007 (RQ-002 / H2):** urađeno 2026-12-15, vidi odjeljak 10 i ADR-082.

## 10. Prioritetna područja: hipoteza H2 potvrđena (TASK-007, ADR-081, ADR-082)

**Pitanje (protokol, RQ-002):** može li agent naučiti da čuva prioritetno područje, i koliko to
košta u ukupnoj šteti? **H2:** prioritetna adaptacija smanjuje gubitke u zoni, uz moguće povećanje
ukupne štete.

**Odgovor: da. H2 je potvrđena na oba budžeta, i to bez ikakve cijene u ukupnoj šteti.**

**Kako smo to izveli (sve zapisano prije podataka, ADR-081):**
- **Zona:** krug poluprečnika 8 ćelija na putu vatre, u nasumično izabranom smjeru (nije uvijek niz
  vjetar). Zona je samo vrijednost: vatra se širi isto kao bez nje.
- **Agent vidi zonu:** 10 novih vrijednosti u opažanju (smjer, udaljenost, koliko je izgorjelo).
  Novi ulazi kreću od nule, pa je agent na startu tačno v3 i jedina razlika je ono što nauči.
- **Čisto poređenje:** P (zona vrijedi 10×) naspram K (isti agent, isti trening, zona vrijedi 1×),
  po 10 nezavisnih agenata.
- **Novi test skup T3:** 187 požara koje agenti nikad nisu vidjeli; prag ≥ 3 pp, Holm preko 2 testa.

**Rezultat (ADR-082):**

| | B=2 | B=4 |
|---|---:|---:|
| gubitak zone, K (bez težine) | 86,9% | 86,0% |
| gubitak zone, **P (s težinom)** | **82,9%** | **82,0%** |
| **P čuva više zone** | **+4,04 pp** [+2,38; +5,89] | **+4,00 pp** [+2,43; +5,73] |
| Holm p | 0,0002 | 0,0002 |
| požari gdje je P bolji / lošiji | 113 / 49 | 124 / 41 |
| agenti (od 10) gdje je P bolji | 10 | 10 |
| ukupno spašeno, P − K | −0,1 pp (nije razlika) | −0,2 pp (nije razlika) |

**Šta smo pokazali:**
1. **Agent je naučio štititi prioritetnu zonu.** Sva tri preregistrovana uslova su ispunjena na oba
   budžeta, a efekat je prisutan kod svih 10 nezavisno treniranih agenata.
2. **Zaštita je besplatna.** H2 je dozvoljavala da ukupna šteta poraste; nije porasla. P spašava
   praktično istu ukupnu površinu kao K i `downwind` (10,7%, 10,8% i 10,3%; razlike nisu
   značajne), a gubi 6,6 pp manje zone od `downwind`.
3. **Agent mijenja ponašanje u pravom smjeru:** prvu jedinicu prema zoni šalje u 30% slučajeva,
   naspram 23% bez težine i 19–20% kod v3.
4. **Sigurnost je ista:** nijedna izgubljena jedinica, bliski susreti bez razlike.

**Poređenje s pravilom koje gađa samo zonu (sekundarno, opisno):** pravilo „prema zoni" šalje svaku
jedinicu prema zoni. Ono čuva još više zone (70,5% gubitka), ali spašava manje ukupne površine (9,0%
naspram 10,7% kod P; razlika nije statistički potvrđena). Agent P tako nudi drugačiji kompromis:
**bolju zaštitu zone od `downwind` i od svih ostalih naučenih politika, bez odricanja od ukupne
površine.** Ograde: zona je sintetička, korištena je jedna težina (10), sve je u simulatoru; medijan
efekta po požaru je ~1 pp, pa najveći dio dobitka dolazi iz požara gdje je zona direktno na udaru.

## Reproducibilnost

- **Configovi:** `configs/frozen/task-051-budget-learning-v3.json` (test 1),
  `configs/frozen/task-057-hybrid-v1.json` (T2) i `configs/frozen/task-007-priority-v1.json` (T3).
- **Izvještaji:** `reports/synthetic/task-051-*.json`, `task-057-*.json`, `task-007-*.json`, manifesti
  T2 i T3 s hashovima.
- **Kod:** `src/wildfire_rl/budget_learning.py`, `src/wildfire_rl/hybrid.py`,
  `src/wildfire_rl/priority.py`, `scripts/run_task051_budget_learning.py`,
  `scripts/run_task057_hybrid.py`, `scripts/run_task007_priority.py`.
- **Grafikoni:** `scripts/plot_task057_synthesis.py data --local-root <R>` (brojevi iz lokalnih
  redova u `task057-synthesis-data.json`), pa `... figures` (SVG iz te tabele).
- **Modeli i redovi** (lokalno, nisu u gitu): `.local/task-051/run-3/`, `.local/task-057/run-1/`,
  `.local/task-007/run-1/`;
  backup v3 modela je u `.local/backups/task-051-v3-full-run-models/`.
- **Poster:** [poster](../../reports/figures/task057-poster.html).
