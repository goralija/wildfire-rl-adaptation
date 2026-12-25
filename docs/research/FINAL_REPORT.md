---
type: Research Note
title: "Završni izvještaj: prilagodba RL agenta budžetima intervencija i zaštiti prioritetnih područja, od simulatora do stvarnih požara 2024 (TASK-051, TASK-057, TASK-007, TASK-052; ADR-070–085)"
description: "Cijeli projekat na jednom mjestu: pitanje, način rada, svaki korak s idejom koju je testirao i onim što je otvorio, sintetički rezultati (poređenje P i K na T3, hibrid A), stvarni FEDS požari TRAIN 2018–19, VALIDATION 2023 i TEST 2024 (jednom), poređenje sa SimFire studijom, ograde i reproducibilnost."
status: current
sources:
  - resource: /docs/specs/DECISION_RECORDS.md
  - resource: /docs/research/FINAL_REPORT_SYNTHETIC.md
  - resource: /docs/research/TASK_051_HISTORY.md
  - resource: /docs/research/ROADMAP_AFTER_TASK051.md
  - resource: /src/wildfire_rl/line_damage.py
  - resource: /src/wildfire_rl/dispatch_control.py
  - resource: /src/wildfire_rl/priority.py
  - resource: /reports/synthetic/task-052-real-train-v1.json
  - resource: /reports/synthetic/task-052-real-validation-v1.json
  - resource: /reports/synthetic/task-052-real-test-v1.json
  - resource: /reports/figures/task052-real-data.json
  - resource: /reports/figures/task057-synthesis-data.json
---
# Završni izvještaj: prilagodba budžetima intervencija i prioritetna područja

Ovaj izvještaj vodi kroz cijeli projekat, od prvog plana TASK-051 (2026-12-07) do jedne ocjene na
požarima iz 2024 (2026-12-17). Svaki korak je zapisan kao **ideja → šta smo uradili → rezultat →
šta je to otvorilo**, jer je svaki korak odredio sljedeći. Kanonske odluke su ADR-070 do ADR-085 u
[DECISION_RECORDS](../specs/DECISION_RECORDS.md), detalji sintetičkog dijela su u
[sintetičkom izvještaju](FINAL_REPORT_SYNTHETIC.md), a hronologija u [historiji](TASK_051_HISTORY.md).
Svi brojevi dolaze iz commitanih izvještaja; grafikoni i njihove tabele brojeva su u `reports/figures/`.

## Šta smo postigli (jedna strana)

1. **Hibrid A ocijenjen je u simulatoru s početnim stanjima iz FEDS-a.** Pravilo `downwind`
   šalje prvu jedinicu, a naučeni agent odlučuje dalje. Hibrid je prošao razvojnu provjeru na
   TRAIN-u (2018–19). Na VALIDATION 2023 i TEST 2024 zadovoljio je kriterij neinferiornosti
   u odnosu na `downwind` uz dopušteni zaostatak od 2 procentna poena (pp) na B=2.
2. **Na TEST-u 2024 prednost hibrida nije statistički potvrđena.** Na 19 požara hibrid je imao
   najveći prosječni spašeni udio (2,03 %), ispred najboljeg fiksnog sektora (1,74 %) i
   `downwind` (1,63 %). Razlika prema `downwind` iznosila je **+0,40 pp** uz 95% interval
   od −0,11 do +0,98 pp (p = 0,14). Hibrid je bio bolji na 10 požara, lošiji na 4 i isti na 5.
3. **H2 je podržana u poređenju P i K na 187 sintetičkih požara (T3, ADR-082).** Oba agenta
   vide zonu. Agent P, koji tokom treninga daje zoni veću težinu, izgubio je u prosjeku oko
   4 pp manje zone od kontrole K na oba budžeta (Holm p = 0,0002). Jednostavno pravilo
   `toward_zone` sačuvalo je još oko 12 pp više zone od P.
4. **H1 nije potvrđena.** Dodatni trening za određeni budžet nije pokazao pouzdanu korist
   u odnosu na osnovnog agenta ili kontrolu s jednako dugim treningom (ADR-077).
   Na T2 je povećanje budžeta s jedne na četiri jedinice povećalo prosječni spašeni udio
   za 5,1 pp kod hibrida A i 4,5 pp kod `downwind`. To je opisno poređenje (ADR-080).
5. **Izbor prve odluke.** Provjera signala u ispitanim postavkama nije pokazala prednost nad
   pravilom u 0 h. U 12 h zabilježen je dobitak od 2–3 pp s buldožerima. To je motivisalo
   podjelu odluka između pravila i agenta.
6. **Sigurnost u simulatoru.** Na TEST-u 2024 hibrid A i `downwind` nisu izgubili nijednu
   jedinicu. Razlika u broju bliskih susreta na B=2 iznosila je −0,01 po epizodi
   (95% interval od −0,07 do +0,03).
7. **Provjera rezultata.** [Dnevnik eksperimenata](EXPERIMENT_LOG.md) povezuje zamrznute
   planove i rezultate. U završnoj provjeri hibrida VALIDATION 2023 i TEST 2024 ocijenjeni
   su po jednom, prema ADR-084 i ADR-085.

![Put projekta](../../reports/figures/task052-fig0_project_map.svg)

## Pojmovi i nazivi

Posteri i grafikoni koriste jednostavne nazive; u ADR-ovima i kodu stoje interni.

| Na posteru i grafikonima | Interni naziv | Značenje |
|---|---|---|
| budžet B | B | broj jedinica (buldožera) koje se mogu poslati: 1, 2 ili 4 |
| pravilo „niz vjetar“ | `downwind` | jedinica ide u sektor u koji vjetar nosi vatru |
| najbolje fiksno pravilo | `sector0` … `sector7` | uvijek isti sektor, izabran naknadno, samo za poređenje |
| (samo) RL agent | v3 (K1e, 60.000 odluka) | MaskablePPO agent koji odlučuje o svim jedinicama |
| hibrid (pravilo + RL) | hibrid A | prvu jedinicu šalje pravilo „niz vjetar“, ostale RL agent |
| hibrid + trening | dotrening B | hibrid dodatno treniran u tom obliku |
| trening za zadani budžet | fine-tuning C2 / C2k | dodatni trening za B=1 ili B=4, naspram početnog agenta i istog treninga na B=2 |
| ručne ekipe → podešene postavke → buldožeri → duže učenje | v1 → K1–K3 → v2 → v3 | koraci učenja na trening požarima |
| 56 / 187 novih požara | test 1 / T2 (i T3 za zonu) | odvojeni sintetički test skupovi |
| težina zone 10 / 1 | P / K | oba agenta vide zonu, a razlikuje se težina zone u nagradi |
| 2018–19 (provjera), 2023 (potvrda), 2024 (završni test) | TRAIN, VALIDATION, TEST 2024 | stvarni FEDS požari |
| pp | procentni poeni | razlika između dva postotka, npr. 2,03 % − 1,63 % = 0,40 pp |

## 1. Pitanje

- **RQ-001 (H1), glavno pitanje:** može li se unaprijed treniran MaskablePPO agent **prilagoditi
  različitim budžetima intervencija** B ∈ {1, 2, 4} i tako smanjiti opožarenu površinu u odnosu na
  početni agent i jednostavna pravila, pri istim požarima i informacijama
  ([protokol](PROTOCOL.md))? Jedinice su u simulatoru buldožeri; one su sredstvo, ne pitanje.
- **RQ-002 (H2):** kako se mijenja kompromis ukupne štete i **zaštite prioritetnih područja**: može
  li agent naučiti čuvati prioritetnu zonu, i koliko to košta u ukupnoj šteti?
- **Završno pitanje (faze 4–6):** da li ono što radi u simulatoru radi i na stvarnim početcima
  požara: stvarni obod i front (FEDS), stvarno gorivo i teren (LANDFIRE), stvarno vrijeme (gridMET)?

## 2. Kako smo radili

- **Simulator i odluke.** CA požar na mapi 256×256 (180 m po ćeliji) s gorivom, reljefom i vremenom
  (`DispatchLineEnv`, ADR-070). U 0, 12, 24 i 36 h agent šalje sljedeću jedinicu u jedan od 8
  sektora oko požara ili ne radi ništa, dok ima budžeta B ∈ {1, 2, 4}. Jedinice putuju, grade
  liniju brzinom koja zavisi od goriva i povlače se pred vatrom.
- **Spašeni udio.** Za isti požar i istu nasumičnost širenja prvo brojimo nove ćelije koje
  bi izgorjele bez intervencije (`N`). U štetu uz intervenciju (`D`) ulaze sve novozapaljene
  ćelije i ćelije izgrađene linije koje bi bez intervencije izgorjele. Preklapanje se broji
  jednom. Ćelije opožarene prije početka epizode izuzete su iz oba broja.
  [Obračun štete](../../src/wildfire_rl/line_damage.py) daje spašeni udio `(N − D) / N`.
  Negativan rezultat znači veću štetu nego bez intervencije.
- **Poređenje.** 8 fiksnih sektora i `downwind` (sektor u koji vjetar nosi vatru), najjače pravilo
  na trening požarima.
- **Pravila igre (od početka do kraja):**
  1. plan, mjera, statistika i prag se zapisuju (ADR + zamrznut config) **prije** mjerenja;
  2. poslije rezultata se mjera ne mijenja i požari se ne izbacuju;
  3. testovi se pišu prije koda;
  4. svaki test skup se ocjenjuje jednom; VALIDATION i TEST samo uz plan.
- **Statistika.** Razlika po požaru (prosjek varijanti širenja, pa 10 nezavisno treniranih agenata),
  upareni sign-flip test, dvonivojski bootstrap (agent × požar) za 95% interval, Holm korekcija gdje
  ima više primarnih testova.

## 3. Put projekta korak po korak

| # | Korak | Ideja koju je testirao | Rezultat | Šta je otvorio |
|---|---|---|---|---|
| 0 | SimFire studija (ADR-030–032) | Može li PPO u SimFire-u na stvarnim požarima biti bolji od heuristike? | Nijedan od 6 primarnih testova ne odbacuje; linije mijenjaju malo (najbolja heuristika 194 ha od 7.416 ha) | Treba brži simulator s realnijom intervencijom → CA platforma |
| 1 | Izbor platforme (ADR-070) | Koji model intervencije reaguje na budžet i realan je? | `dispatch`: jedinice putuju, kopaju, povlače se; reaguje na budžet | Platforma za sve dalje korake, i sintetičke i stvarne |
| 2 | v1 → v3 (ADR-072–076) | Može li PPO naučiti raspoređivanje? | v1 i v2 ne; v3 (buldožeri, više istraživanja) +1,69 pp na trening požarima | Treba provjera na novim požarima |
| 3 | Provjera signala (ADR-074) | Šta se iz opažanja **uopšte** može naučiti, bez učenja? | U 0 h prag U2 nije dostignut. U 12 h dobitak s buldožerima iznosi 2–3 pp. | Ključ za hibrid |
| 4 | Test 1, 56 novih požara (ADR-077) | Prenosi li se prednost v3? Pomaže li fine-tuning po budžetu? | v3 −1,65 pp; fine-tuning nije pokazan (H1) | Zašto gubi? |
| 5 | Analiza gubitaka | Gdje i zašto agent gubi? | Mijenja prvu odluku u 75 % slučajeva i gubi tamo gdje pravilo pogađa | Vratiti prvu odluku pravilu |
| 6 | Hibrid A i dotrening B, T2 (ADR-079/080) | Pomaže li podjela odluka? | A je na B=2 u prosjeku +0,89 pp iznad `downwind`. Nijedan od četiri testa nije prošao prag. | Tim je odabrao A za provjeru na podacima FEDS |
| 7 | Prioritetna zona, T3 (ADR-081/082) | Mijenja li težina zone u nagradi njenu zaštitu? | P gubi oko 4 pp manje zone od K na oba budžeta | H2 je podržana za sintetičku zonu |
| 8 | Stvarni TRAIN (ADR-083) | Radi li zaključani hibrid A na stvarnim početcima? | Kapija D6 prolazi: tehnički ispravno, +0,07 pp, sigurno | Smije se na VALIDATION |
| 9 | VALIDATION 2023 (ADR-084) | Nije li lošiji od pravila na novim stvarnim požarima? | **Nije lošiji** (−0,16 pp, granica −2 pp) | Smije se na TEST |
| 10 | TEST 2024 (ADR-085) | Da li hibrid zadovoljava isti kriterij na novom skupu? | Neinferiornost u granici 2 pp. Razlika od +0,40 pp nije dokaz prednosti. | Kraj plana ADR-078 |

## 4. Sintetički dio ukratko

Detalji, tabele i grafikoni 1–6 su u [sintetičkom izvještaju](FINAL_REPORT_SYNTHETIC.md). Ovdje su
koraci koji su odredili završni dio.

**Provjera signala (ADR-074).** Pri prvoj odluci (0 h) ni kNN ni ridge nisu ispunili
kriterij U2 za prednost nad najboljim fiksnim izborom. Za drugu odluku (12 h) u postavkama s buldožerima
izmjeren je dobitak od 2–3 pp. Nalaz se odnosi na ispitane metode i dostupna opažanja.

![Provjera signala](../../reports/figures/task057-fig2_signal_check.svg)

**Hibrid A na T2.** U odnosu na `downwind`, v3 je u prvom testu na B=2 imao razliku −1,65 pp.
Hibrid A je na T2 imao +0,89 pp na B=2 i +0,60 pp na B=4. Rezultati dolaze s različitih skupova
požara pa se iz njihove razlike ne može izdvojiti učinak prve odluke. Na T2 nijedna razlika
nije dostigla unaprijed zadani prag od 1 pp.

![Put od v1 do hibrida](../../reports/figures/task057-fig1_journey.svg)

**Na T3 je P izgubio 4,04 pp manje zone od K na B=2 i 4,00 pp manje na B=4.** Smjer razlike
bio je isti kod svih deset parova agenata. Za ukupni spašeni udio razlike P − K iznosile su
−0,12 pp i −0,18 pp. Oba 95% intervala uključuju nulu. Detalji su u odjeljku 10
[sintetičkog izvještaja](FINAL_REPORT_SYNTHETIC.md).

## 5. Stvarni požari: TRAIN, VALIDATION i TEST 2024

### 5.1 Zašto tri faze i šta svaka znači

| Faza | Uloga | Šta se smije | Odluka |
|---|---|---|---|
| TRAIN 2018–19 | provjera prenosa na stvarne početke | gledati koliko god treba, ali ništa ne trenirati | kapija D6 (tehnički, prosjek ≥ 0, sigurnost) |
| VALIDATION 2023 | prva nezavisna provjera | jednom, uz plan ADR-084 | neinferiornost 2 pp |
| TEST 2024 | konačna provjera | jednom, posljednji, uz plan ADR-085; zaključan u kodu | ista odluka kao VALIDATION |

Politika je **zaključana** prije prvog stvarnog požara: isti 10 v3 modela (sha256 u configu), isto
pravilo za prvu jedinicu, bez ijednog koraka treninga na stvarnim podacima. Tako svaka faza mjeri
prenos, a ne prilagođavanje.

### 5.2 Podaci: od zapisa o požaru do ocjene, ista pravila svaki put

![Lijevak podataka](../../reports/figures/task052-fig9_real_funnel.svg)

- **Izvor požara:** FPA-FOD (izdanje 2026-06-15), požari ≥ 5.000 akri u 10 zapadnih država, s MTBS ID-em,
  poznatim datumom i lokacijom.
- **Spoj s FEDS-om:** jedan jedini FEDS požar čiji start je −1/+2 dana od otkrića i čiji obod je unutar
  3 km od tačke otkrića u prvih 24 h; pet uzastopnih 12-satnih stanja do +48 h; jedan zapis po FEDS
  požaru.
- **Ulazi u simulator:** početni FEDS obod i front, LANDFIRE gorivo (FBFM13) i teren, gridMET vjetar i
  vlažnost goriva po 12-satnim segmentima. Cijeli raster 256×256 (D7), vjetar 0,10 × gridMET (D3),
  2 varijante širenja po požaru (D5).
- **Filter rasta (D4):** požar se ocjenjuje ako bi bez linija za 60 h zahvatio ≥ 500 novih ćelija. Na
  manjim požarima linija nema šta da spasi. Filter je isti u sve tri faze i nije mijenjan.
- **TEST kohorta:** napravljena istim kodom tek pošto je **kapija ponovljivosti** pokazala da taj kod na
  2023 daje tačno 56 redova okvira i tačno 20 VALIDATION epizoda. Od 109 zapisa za 2024, 40 ima
  jedinstven FEDS spoj; Monkey Creek ne staje u mapu (naveden, ne ocjenjuje se); 19 prolazi filter.

**Zašto LANDFIRE LF2023 za TEST 2024 (curenje informacije).** LF2023 opisuje pejzaž do kraja 2023,
dakle prije požara iz 2024. LF2024 nije korišten jer bi vjerovatno već sadržao same požare iz 2024
(izgorjele površine ponovo mapirane kao poremećeno gorivo), pa bi politika „vidjela“ ishod po kojem se
ocjenjuje. LF2022, korišten za VALIDATION, više ne postoji na LANDFIRE servisu. Zato se izdanje goriva
razlikuje po fazama (TRAIN LF2016, VALIDATION LF2022, TEST LF2023); to je ograničenje, ne izbor
napravljen po rezultatima.

### 5.3 Rezultati

![Rezultati po fazi](../../reports/figures/task052-fig7_real_tests.svg)

| Faza | Požari u ocjeni | A − `downwind` B=2 | 95% interval | Bolji / isti / lošiji | B=4 | Presuda |
|---|---:|---:|---|---|---:|---|
| TRAIN 2018–19 | 46 (81 var.) | +0,07 pp | [−0,48; +0,71] | 16 / 20 / 10 | +0,13 pp | kapija D6 prolazi |
| VALIDATION 2023 | 7 (13 var.) | −0,16 pp | [−0,67; +0,14] | 2 / 4 / 1 | −0,11 pp | **nije lošiji** |
| **TEST 2024** | **19 (34 var.)** | **+0,40 pp** | [−0,11; +0,98] | **10 / 5 / 4** | +0,47 pp | **nije lošiji** |

![Spašeni udio po politici](../../reports/figures/task052-fig8_real_saved.svg)

- **Tehnički ispravno u sve tri faze:** svaki požar koji staje u mapu je učitan (98/98, 20/20, 39/39);
  na B=1 hibrid A je tačno jednak `downwind` na svakoj varijanti (provjera da kod radi kako je zamišljeno);
  nijedna nedozvoljena akcija.
- **Sigurnost u simulatoru.** Na B=2 hibrid A zadovoljio je sigurnosni uslov u sve tri faze.
- **TEST 2024.** Hibrid A imao je najveći prosječni spašeni udio (2,03 %), ispred najboljeg fiksnog pravila
  (1,74 %), v3 samog (1,65 %) i `downwind` (1,63 %). Pozitivna razlika na 10 od 14 požara gdje razlika
  postoji. Drugi korak („bolji“) ne prolazi (p = 0,14, donja granica −0,11 pp), pa se poboljšanje
  prijavljuje opisno.
- Na TRAIN-u i VALIDATION-u najveći prosječni spašeni udio imalo je naknadno izabrano
  pravilo `sector0` (2,48 % i 0,50 %). Na VALIDATION-u je u ocjenu ušlo sedam požara.
- **Opisno poređenje s v3 na istim požarima.** Na B=2 razlika A − v3 iznosila je +0,21 pp
  na VALIDATION-u i +0,38 pp na TEST-u.

![Broj požara](../../reports/figures/task052-fig10_real_wins.svg)

### 5.4 Šta znači granica od 2 pp

Za B=2 na TEST-u donja granica 95% intervala (−0,11 pp) prelazi prag neinferiornosti
(−2 pp), ali je ispod nule. Uz zadovoljene tehničke i sigurnosne uslove to daje presudu
`not_worse`. Za presudu `better` donja granica morala je biti iznad nule i p ispod 0,05.
[Rezultat TEST-a](../../reports/synthetic/task-052-real-test-v1.json) ne ispunjava te uslove.

## 6. Odnos prema SimFire studiji (ADR-030–032)

| | SimFire studija | Ovaj projekat |
|---|---|---|
| Simulator | SimFire (pinovan), kalibracija ADR-031 | CA platforma `dispatch` |
| Trening | PPO na 98 stvarnih TRAIN požara | samo sintetički požari; **nijedan stvarni** |
| Pitanje | razlikuje li se PPO od heuristike (6 testova, Holm) | neinferiornost s granicom 2 pp, pa „bolji“ |
| Stvarni požari | TRAIN, VALIDATION | TRAIN, VALIDATION i **TEST 2024** |
| Nalaz | Nije utvrđena prednost PPO-a nad slučajnom linijom ili najboljom heuristikom | Na VALIDATION i TEST skupu potvrđena je neinferiornost prema `downwind` u granici 2 pp |

## 7. Šta to znači

1. **Podjela odluka ostaje kandidat za dalja ispitivanja.** Na T2 hibrid A je imao veći
   prosječni spašeni udio od `downwind` na oba budžeta. Oba intervala razlike uključuju nulu.
2. **Dodatni trening nije pokazao prednost.** Na istom skupu T2 dotrening B zaostao je za
   hibridom A u prosjeku 0,25 pp na B=2 i 0,41 pp na B=4. Poređenje je sekundarno.
3. **Zaštita zone zavisi od izbora poređenja.** P je na oba budžeta izgubio manje sintetičke
   zone od K. U odvojenom opisnom poređenju najviše zone sačuvalo je pravilo `toward_zone`.
4. **Domet provjere na FEDS-u.** Hibrid je prošao provjere s novim početnim stanjima bez
   dodatnog treninga. Širenje vatre i intervencije su simulirani, pa iz ovih rezultata
   ne možemo procijeniti učinak ekipa na terenu.

## 8. Ograde

- **Širenje vatre je CA simulator projekta** sa zamrznutom kalibracijom (ADR-031), ne fizički
  validiran model; rezultat ne govori o stvarnom gašenju.
- **Opažanja i akcije.** Agent MaskablePPO bira sektor ili čeka, a skripta upravlja kretanjem
  i radom buldožera. Model v3 prima 82 vrijednosti. P i K primaju još deset podataka o zoni,
  ukupno 92. Razlikuje ih težina zone u nagradi.
- **Malo požara po fazi** (46, 7, 19 u ocjeni), pa su intervali široki; „nije lošiji u granici 2 pp“
  je slabija tvrdnja od „jednak“.
- **Izdanje goriva se razlikuje po fazama** (LF2016 / LF2022 / LF2023), iz razloga u 5.2.
- **FEDS obodi su satelitske procjene** (375 m), ne terenska mjerenja; FPA-FOD tačka otkrića nije
  provjerena tačka paljenja; kohorta su veliki požari na zapadu SAD-a.
- **Prioritetna zona je sintetička** maska vrijednosti; na stvarnim požarima urbani podskup je bio
  premali (1 požar na TEST-u) za ikakav zaključak.

## 9. Reproducibilnost

- **Planovi:** `configs/frozen/task-051-budget-learning-v3.json`, `task-057-hybrid-v1.json`,
  `task-007-priority-v1.json`, `task-052-real-train-v1.json`, `task-052-real-validation-v1.json`,
  `task-052-real-test-v1.json` (sha256 zakucan u `wildfire_rl.test_gate`).
- **Izvještaji:** `reports/synthetic/task-0*.json`; stvarni požari:
  `reports/synthetic/task-052-real-{train,validation,test}-{manifest,v1}.json`; kohorta i provjere:
  `data/manifests/feds-episode-cohort-v1.json`, `feds-episode-cohort-test2024-v1.json`,
  `reports/real-fire-data/test2024-*.json`, `feds-simfire-*-test*.json`.
- **Kod:** `src/wildfire_rl/{budget_learning,hybrid,priority,real_cases,test_gate}.py`,
  `scripts/run_task0{51,57,07,52}_*.py`, `scripts/build_test2024_cohort.py`.
- **Grafikoni:** `scripts/plot_task057_synthesis.py` (sintetički, 1–6) i
  `scripts/plot_task052_real_fires.py data|figures` (stvarni požari i mapa projekta, iz commitanih
  izvještaja).
- **Poster:** [završni poster](../../reports/figures/final-poster.html)
  ([PDF](../../reports/figures/final-poster.pdf)); sintetički poster ostaje u
  `reports/figures/task057-poster.html`.
- **Modeli i redovi** (lokalno, nisu u gitu): `.local/task-051/run-3/`, `.local/task-057/run-1/`,
  `.local/task-007/run-1/`, `.local/task-052/`.
