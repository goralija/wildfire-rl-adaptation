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

1. **Politika naučena samo u simulatoru prenosi se na stvarne požare koje nikad nije vidjela.**
   Hibrid A (prvu jedinicu šalje pravilo `downwind`, dalje odlučuje naučeni agent) prošao je sve
   tri unaprijed zapisane provjere na stvarnim FEDS požarima, bez ijednog koraka treninga na njima:
   kapiju na TRAIN-u (2018–19), VALIDATION 2023 i **TEST 2024**, koji je otvoren i ocijenjen jednom,
   na kraju.
2. **Na TEST-u 2024 hibrid A je spasio najviše od svih politika:** 2,03 % naspram 1,74 % za najbolje
   fiksno pravilo i 1,63 % za `downwind` (B=2). Razlika prema `downwind` je **+0,40 pp**
   [−0,11; +0,98]; bolji je na **10** požara, lošiji na 4, isti na 5. Presuda: **„nije lošiji“**;
   „bolji“ se po planu ne tvrdi (p = 0,14).
3. **H2 je podržana u poređenju P i K na 187 sintetičkih požara (T3, ADR-082).** Oba agenta
   vide zonu. Agent P, koji tokom treninga daje zoni veću težinu, izgubio je u prosjeku oko
   4 pp manje zone od kontrole K na oba budžeta (Holm p = 0,0002). Jednostavno pravilo
   `toward_zone` sačuvalo je još oko 12 pp više zone od P.
4. **Odgovor na glavno pitanje (RQ-001, budžeti):** budžet djeluje i naučena politika ga koristi
   bolje od pravila (B=1 → B=4: hibrid A +5,1 pp, `downwind` +4,5 pp, 187 novih požara), ali poseban
   fine-tuning za zadani budžet ne donosi dokazivu korist ni prema osnovnom agentu ni prema kontroli
   iste dužine (H1 nije potvrđena, ADR-077/080). Taj jasan negativan odgovor govori gdje se učenje
   isplati: u odlukama s informacijom i kod eksplicitnog cilja (H2).
5. **Ključna ideja projekta je strukturna:** provjera signala bez učenja pokazala je da se prva
   odluka ne može naučiti preko pravila, a druga može. Vraćanjem prve odluke pravilu isti agenti su
   prešli s −1,65 pp na +0,89 pp na novim sintetičkim požarima, a na stvarnim požarima ostali su
   ispravni, sigurni i barem jednako dobri kao pravilo.
6. **Sigurnost:** nijedna naučena politika ni u jednoj fazi nije izgubila jedinicu; bliski susreti
   su svuda unutar unaprijed zapisane granice.
7. **Način rada je i sam rezultat:** svaki plan, mjera i prag zapisani su prije mjerenja (ADR i
   zamrznut config sa sha256), testovi su pisani prije koda, svaki test skup je gledan jednom, a
   TEST 2024 je bio zaključan u kodu dok plan nije zamrznut.

![Put projekta](../../reports/figures/task052-fig0_project_map.svg)

## Pojmovi i nazivi

Posteri i grafikoni koriste jednostavne nazive; u ADR-ovima i kodu stoje interni.

| Na posteru i grafikonima | Interni naziv | Značenje |
|---|---|---|
| budžet B | B | broj jedinica (buldožera) koje se mogu poslati: 1, 2 ili 4 |
| pravilo „niz vjetar“ | `downwind` | jedinica uvijek ide u sektor u koji vjetar nosi vatru; najjače jednostavno pravilo |
| najbolje fiksno pravilo | `sector0` … `sector7` | uvijek isti sektor, izabran naknadno, samo za poređenje |
| (samo) RL agent | v3 (K1e, 60.000 odluka) | MaskablePPO agent koji odlučuje o svim jedinicama |
| hibrid (pravilo + RL) | hibrid A | prvu jedinicu šalje pravilo „niz vjetar“, ostale RL agent |
| hibrid + trening | dotrening B | hibrid dodatno treniran u tom obliku |
| trening za zadani budžet | fine-tuning C2 / C2k | dodatni trening za B=1 ili B=4, naspram početnog agenta i istog treninga na B=2 |
| ručne ekipe → podešene postavke → buldožeri → duže učenje | v1 → K1–K3 → v2 → v3 | koraci učenja na trening požarima |
| 56 / 187 novih požara | test 1 / T2 (i T3 za zonu) | odvojeni sintetički test skupovi |
| težina zone 10 / 1 | P / K | oba agenta vide zonu, a razlikuje se težina zone u nagradi |
| 2018–19 (provjera), 2023 (potvrda), 2024 (završni test) | TRAIN, VALIDATION, TEST 2024 | stvarni FEDS požari |
| pp | procentni poeni | razlika u spašenom udjelu površine naspram „ne radi ništa“ |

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
- **Mjera.** Spašeni udio: koliko je manje izgorjelo nego bez ikakve intervencije, uz istu
  nasumičnost vatre.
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
| 3 | Provjera signala (ADR-074) | Šta se iz opažanja **uopšte** može naučiti, bez učenja? | Prva odluka (0 h): ništa preko pravila. Druga (12 h): +2–3 pp | Ključ za hibrid |
| 4 | Test 1, 56 novih požara (ADR-077) | Prenosi li se prednost v3? Pomaže li fine-tuning po budžetu? | v3 −1,65 pp; fine-tuning nije pokazan (H1) | Zašto gubi? |
| 5 | Analiza gubitaka | Gdje i zašto agent gubi? | Mijenja prvu odluku u 75 % slučajeva i gubi tamo gdje pravilo pogađa | Vratiti prvu odluku pravilu |
| 6 | Hibrid A i dotrening B, T2 (ADR-079/080) | Podjela posla: pravilo prvo, agent poslije | A +0,89 pp, svih 10 agenata iznad pravila, 108:66 požara; B ne dodaje | Najbolja politika projekta → kandidat za stvarne požare |
| 7 | Prioritetna zona, T3 (ADR-081/082) | Mijenja li težina zone u nagradi njenu zaštitu? | P gubi oko 4 pp manje zone od K na oba budžeta | H2 je podržana za sintetičku zonu |
| 8 | Stvarni TRAIN (ADR-083) | Radi li zaključani hibrid A na stvarnim početcima? | Kapija D6 prolazi: tehnički ispravno, +0,07 pp, sigurno | Smije se na VALIDATION |
| 9 | VALIDATION 2023 (ADR-084) | Nije li lošiji od pravila na novim stvarnim požarima? | **Nije lošiji** (−0,16 pp, granica −2 pp) | Smije se na TEST |
| 10 | TEST 2024 (ADR-085) | Isto pitanje, jednom, na godini koju niko nije gledao | **Nije lošiji**, +0,40 pp, **najviše spašeno od svih politika** | Kraj plana ADR-078 |

## 4. Sintetički dio ukratko

Detalji, tabele i grafikoni 1–6 su u [sintetičkom izvještaju](FINAL_REPORT_SYNTHETIC.md). Ovdje su
koraci koji su odredili završni dio.

**Provjera signala je odredila arhitekturu.** Bez ikakvog učenja ona mjeri da li se iz opažanja može
izabrati bolje od najboljeg fiksnog pravila. Prva odluka (0 h) ni u jednoj postavci nema naučiv
dobitak, a druga (12 h) s buldožerima ima +2–3 pp. To objašnjava i zašto je v3 sam gubio: mijenjao je
baš odluku koja se ne može naučiti.

![Provjera signala](../../reports/figures/task057-fig2_signal_check.svg)

**Hibrid A je pretvorio gubitak u dobitak, bez novog treninga.** Isti v3 modeli, uz pravilo za prvu
jedinicu, na 187 potpuno novih požara (T2) daju +0,89 pp (B=2) i +0,60 pp (B=4) iznad `downwind`,
iznad pravila kod svih 10 agenata. Preregistrovani prag (≥ 1 pp) nije pređen, pa je to opisni nalaz;
zato je za stvarne požare tim izabrao **neinferiornost** kao pitanje, uz „bolji“ samo kao drugi korak.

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
- **Sigurno:** 0 izgubljenih jedinica; razlika bliskih susreta oko nule (TEST −0,01 [−0,07; +0,03]).
- **TEST 2024:** hibrid A spašava najviše od svih politika (2,03 %), ispred najboljeg fiksnog pravila
  (1,74 %), v3 samog (1,65 %) i `downwind` (1,63 %). Pozitivna razlika na 10 od 14 požara gdje razlika
  postoji. Drugi korak („bolji“) ne prolazi (p = 0,14, donja granica −0,11 pp), pa se poboljšanje
  prijavljuje opisno.
- **Pošteno o TRAIN-u i VALIDATION-u:** tamo je najbolje fiksno pravilo (`sector0`, izabrano poslije)
  spasilo više od A (2,48 % i 0,50 %); A je bio u rangu `downwind`. Na VALIDATION-u svi spašavaju vrlo
  malo (≤ 0,5 %), jer prolazi samo 7 požara.
- **Prva odluka po pravilu pomaže i ovdje:** A − v3 sam je +0,21 pp na VALIDATION-u i +0,38 pp na
  TEST-u, isto kao u simulatoru.

![Broj požara](../../reports/figures/task052-fig10_real_wins.svg)

### 5.4 Zašto su razlike male

Linije na ovim stvarnim početcima spase oko 2 % izgorjelog (u SimFire studiji 194 ha od 7.416 ha, oko
2,6 %). Požari koji prolaze filter su veliki i brzi, a dvije do četiri linije u 36 h mijenjaju malo.
Zato su i razlike među politikama male u apsolutnom iznosu, a granica od 2 pp je zadana prema tome šta
bi bila praktično važna razlika. Rezultat zato treba čitati kao: **politika iz simulatora je na
stvarnim početcima ispravna, sigurna i barem jednako dobra kao pravilo, a na 2024 u prosjeku najbolja.**

## 6. Odnos prema SimFire studiji (ADR-030–032)

| | SimFire studija | Ovaj projekat |
|---|---|---|
| Simulator | SimFire (pinovan), kalibracija ADR-031 | CA platforma `dispatch` |
| Trening | PPO na 98 stvarnih TRAIN požara | samo sintetički požari; **nijedan stvarni** |
| Pitanje | razlikuje li se PPO od heuristike (6 testova, Holm) | neinferiornost s granicom 2 pp, pa „bolji“ |
| Stvarni požari | TRAIN, VALIDATION | TRAIN, VALIDATION i **TEST 2024** |
| Nalaz | PPO se ne razlikuje od slučajne legalne linije ni od najbolje heuristike | hibrid A nije lošiji od pravila nigdje; na TEST-u u prosjeku najbolji |

Obje studije vide isto: na ovim stvarnim požarima linije mijenjaju malo, pa se naučene politike i
jednostavna pravila malo razlikuju. Ovaj projekat dodaje tri stvari: (1) prenos bez ikakvog treninga
na stvarnim podacima, (2) formalnu neinferiornost umjesto „nema razlike“, i (3) netaknut TEST 2024.

## 7. Šta to znači

1. **Struktura je važnija od količine treninga.** Najveći pomak u projektu napravila je ideja, ne
   računanje: odluku koja se ne može naučiti prepustiti pravilu, a agentu ostaviti odluke s
   informacijom. Ta ideja je izdržala put od sintetičkih do stvarnih požara.
2. **Dodatni trening se ne prenosi sam od sebe.** v3 i dotrening B su podigli rezultat na trening
   požarima, ali ne na novim. Generalizacija je došla iz strukture (hibrid), ne iz više koraka PPO-a.
3. **Zaštita zone zavisi od izbora poređenja.** P je na oba budžeta izgubio manje sintetičke
   zone od K. U odvojenom opisnom poređenju najviše zone sačuvalo je pravilo `toward_zone`.
4. **Simulator → stvarnost je moguć za odluke, ne za brojeve.** Zaključana politika radi ispravno i
   sigurno na stvarnim početcima i nije lošija od pravila. Apsolutni dobici su mali jer su i dobici
   linija na ovim požarima mali.
5. **Za praksu (oprezno):** `downwind` za prvu jedinicu je jak i siguran izbor; učenje ima smisla za
   kasnije odluke, kad se vidi kuda je vatra krenula, i za jasno zadane prioritete.

## 8. Ograde

- **Širenje vatre je CA simulator projekta** sa zamrznutom kalibracijom (ADR-031), ne fizički
  validiran model; rezultat ne govori o stvarnom gašenju.
- **Jedinice su skriptovani buldožeri;** jedan učenik (MaskablePPO, mreža 64×64), opažanje od 82
  vrijednosti.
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
