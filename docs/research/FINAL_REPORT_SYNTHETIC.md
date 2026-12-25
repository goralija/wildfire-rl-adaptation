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
  - resource: /src/wildfire_rl/line_damage.py
  - resource: /src/wildfire_rl/priority.py
  - resource: /configs/frozen/task-007-priority-v1.json
  - resource: /reports/synthetic/task-007-priority-v1.json
  - resource: /reports/synthetic/task-007-t3-manifest.json
---
# Završni izvještaj: sintetički dio

> **Cijeli projekat, uključujući stvarne požare (TRAIN, VALIDATION i TEST 2024), je u
> [završnom izvještaju](FINAL_REPORT.md).** Ovaj dokument je detaljni sintetički dio.

Ovaj izvještaj sažima sav rad od plana TASK-051 (2026-12-07) do rezultata TASK-007 (2026-12-15).
Kanonske odluke su ADR-071 do ADR-082 u [DECISION_RECORDS](../specs/DECISION_RECORDS.md), a
hronologija s tokom odluka je u [historiji](TASK_051_HISTORY.md). Svi brojevi dolaze iz
commitanih izvještaja u `reports/synthetic/`; grafikoni i njihova tabela brojeva su u
`reports/figures/`.

## Glavni nalazi i šta smo postigli

1. **Planovi provjere.** Za oba istraživačka pitanja unaprijed su zadani primarni testovi,
   mjere i pragovi. [Dnevnik eksperimenata](EXPERIMENT_LOG.md) povezuje planove i rezultate.
2. **H2 je podržana na sintetičkom skupu T3 (ADR-082).** Oba agenta vide zonu. Agent P
   tokom treninga daje zoni desetostruku težinu, a kontrola K jednaku kao ostatku površine.
   Na 187 požara P je u prosjeku izgubio oko 4 procentna poena (pp) manje zone od K na oba
   budžeta (Holm p = 0,0002). Razlika u ukupno spašenoj površini nije statistički utvrđena.
3. **Hibrid A na T2** prepušta prvu odluku pravilu `downwind`. U odnosu na to pravilo
   spašeni udio u prosjeku je bio veći za 0,89 pp na B=2 i 0,60 pp na B=4.
   Obje razlike su ispod unaprijed zadanog praga od 1 pp.
4. **H1 nije potvrđena.** Dodatni trening za zadani budžet nije pokazao pouzdanu korist.
5. **Sigurnost u simulatoru.** Na prvom testu i T2 naučene politike zadovoljile su sigurnosni
   uslov. Na T3 ni P ni K nisu izgubili nijednu jedinicu.
6. **Ponovljivost.** U repozitoriju su kod, testovi, zamrznute konfiguracije i sažeci rezultata.
   Modeli i pojedinačni zapisi epizoda čuvaju se lokalno.

## Sažetak

1. **Pitanje:** može li RL agent (MaskablePPO) koji raspoređuje B buldožera spasiti više od
   jednostavnog pravila `downwind`, i pomaže li dodatni trening za zadani B?
2. **Agent sam ne nadmašuje pravilo na novim požarima.** Na trening požarima je bio +1,7 pp iznad
   `downwind`, a na 56 novih požara **−1,65 pp** (ADR-077). Fine-tuning po budžetu nije pokazan.
3. **Prva odluka je mogući izvor gubitka.** Agent u 75% slučajeva bira drugačiji početni
   sektor od pravila. Pri toj odluci provjera signala nije pokazala pouzdanu prednost (ADR-074).
4. **Hibrid** (prvu jedinicu šalje `downwind`, dalje odlučuje isti agent) na 187 potpuno novih
   požara je **+0,89 pp (B=2)** i **+0,60 pp (B=4)** iznad `downwind`. Bolji je na 108 i 117
   požara, a lošiji na 66, i iznad pravila kod svih 10 agenata.
5. **Prag nije prođen.** Ni hibrid ni dotrening ne prolaze preregistrovani prag (prosjek ≥ 1 pp,
   Holm p < 0,05, donja granica > 0). Dodatni trening samo za odluke od 12 h ne dodaje ništa
   (B − A = −0,25 pp).
6. Naučene politike zadovoljile su sigurnosni prag. Nijedna jedinica nije izgubljena.
7. **Ograda:** sve važi za sintetički CA simulator sa skriptovanim buldožerima. Stvarni FEDS
   VALIDATION i TEST 2024 nisu korišteni.
8. Rezultati za RQ-001 i RQ-002 iz [protokola](PROTOCOL.md) odnose se na različite ciljeve.
   Odjeljak 10 prikazuje poređenje P i K za zaštitu zone i odvojeno poređenje s pravilom
   `toward_zone`.

## 1. Pitanje i simulator

- **Simulator:** sintetički CA požar na mapi 256×256 s vremenom, gorivom i reljefom
  (`DispatchLineEnv`, platforma `dispatch`, ADR-070). Jedinice putuju, grade liniju i povlače se
  pred vatrom.
- **Odluke:** u 0, 12, 24 i 36 h agent bira „ništa“ ili jedan od 8 sektora oko požara za sljedeću
  jedinicu, dok ima budžeta B ∈ {1, 2, 4}.
- **Spašeni udio** računa se prema istom požaru bez intervencije. U štetu ulaze novozapaljene
  ćelije i ćelije linije koje bi bez intervencije izgorjele. Svaka se broji samo jednom.
  [Obračun štete](../../src/wildfire_rl/line_damage.py) isključuje početno opožarenu površinu.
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
  | trening | 119 od 134 požara (72000–72199, 376 slučajeva) | trening i provjere učenja |
  | test 1 | 56 od 65 požara (73000–73099, 95 slučajeva) | ADR-077 |
  | T2 | 187 požara (76000–76325, 328 slučajeva) | hibrid i dotrening, ADR-079/080 |
  | T3 | 187 požara (321 slučaj) | prioritetna zona, ADR-081/082 |

  U TASK-051 požar ulazi u uzorak ako barem jedna varijanta bez intervencije zahvati
  500 ili više novih ćelija. Od 65 početnih testnih požara devet nije imalo takvu varijantu.
  [Zapis uzorka](../../reports/synthetic/task-051-budget-learning-v1.json) sadrži sve isključene
  varijante. Kasnije provjere na podacima FEDS opisane su u odjeljku 9.

- **Statistika:**
  - razlika po požaru (prosjek varijanti širenja, pa 10 agenata);
  - dvostrani upareni sign-flip test, Holm korekcija preko primarnih testova, dvonivojski
    bootstrap (agent × požar) za 95% interval.
- **Pragovi za korist.** Za prvi test i T2 tražena je razlika od najmanje 1 pp u spašenom
  udjelu, a za T3 smanjenje gubitka zone za najmanje 3 pp. U oba slučaja donja granica
  95% intervala mora biti iznad nule i p nakon Holmove korekcije ispod 0,05.
  Za [prvi test](../../configs/frozen/task-051-budget-learning-v3.json) i
  [T2](../../configs/frozen/task-057-hybrid-v1.json) vrijedi i sigurnosni uslov. Gornja granica
  95% intervala razlike u broju bliskih susreta smije biti najviše +0,25 po epizodi. Broj
  izgubljenih jedinica za svako sjeme ne smije premašiti rezultat pravila `downwind`.
  [Plan za T3](../../configs/frozen/task-007-priority-v1.json) odvojeno prati promjenu
  ukupnog spašenog udjela. Pad veći od 2 pp posebno se ističe i ne odlučuje o H2.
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

- U 0 h nijedna postavka nije prošla prag U2.
- U 12 h postavke s buldožerima (S1, S2) ostvarile su dobitak od 2 do 3 pp.
  Postavka s ručnim ekipama (S0) nije prošla prag.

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
- **Prva odluka.** Agent u 75% slučajeva šalje prvu jedinicu u drugi sektor, najčešće susjedni.
- **Hibrid (desni panel):** veliki gubici na požarima gdje `downwind` pogađa uglavnom nestaju.

## 6. Hibrid A i dotrening B na T2 (ADR-079, ADR-080)

Provjera signala i analiza gubitaka motivisale su provjeru hibrida. Za prvu odluku u 0 h
tim je izabrao `downwind`. Za kasnije odluke preregistrovane su dvije varijante (ADR-078/079).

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

1. **Rezultati s različitih skupova.** Razlike prema `downwind` na B=2 iznose −1,65 pp za
   v3 na prvom testu i +0,89 pp za hibrid A na T2. Iz te usporedbe ne možemo izdvojiti
   koliko je promjena prve odluke doprinijela rezultatu.
2. **Na istom skupu T2** dotrening B u prosjeku je zaostao za hibridom A na oba budžeta.
   Nijedan od četiri primarna testa prema `downwind` nije prošao prag.
3. **Promjena budžeta.** Pri prelasku s B=1 na B=4 spašeni udio porastao je za 4,5 pp kod
   `downwind` i 5,1 pp kod hibrida A. Ta opisna razlika ne testira korist dotreninga za
   pojedinačni budžet.
4. **Prioritetna zona.** Poređenje P i K na T3 podržava H2 za sintetičku zonu (odjeljak 10).

## 8. Ograde

- **Simulator:** sintetički CA, ne fizički validiran model. Buldožeri su skriptovani (brzine po
  NWCG tablicama), a ručne ekipe u ovoj postavci gotovo ne djeluju.
- **Učenik:** jedna porodica (MaskablePPO), mreža 64×64, ograničeno računanje (~33 h za v3, ~8,5 h
  za B).
- **Opažanje.** Model v3 prima 82 vrijednosti. Za ispitivanje H2 oba agenta dobivaju još
  deset obilježja zone, ukupno 92 ([opis ulaza](DISPATCH_CONTROL_ENV.md)).
- **Test skupovi:** isti generator i populacija kao trening (novi seedovi), pa tvrdnje važe za
  simulator, ne za stvarne požare.
- **Mjere.** U RQ-001 pratimo ukupni spašeni udio bez težina. U RQ-002 glavna mjera je
  gubitak zone. Ukupni spašeni udio prikazuje moguću cijenu te zaštite.
- **RQ-002 / H2 (odjeljak 10):** zona je sintetička maska vrijednosti na putu vatre, ne naselje;
  jedna težina (10) i jedan učenik. Stvarni požari imaju malo urbanog goriva, pa se rezultat ne
  prenosi direktno na zaštitu naselja.

## 9. Šta je slijedilo (faze 4–6)

Zaključani hibrid A prošao je razvojnu provjeru na početnim stanjima iz FEDS-a 2018–19.
Na VALIDATION 2023 i TEST 2024 zadovoljio je kriterij neinferiornosti prema `downwind` u
granici 2 pp na B=2. Prednost nije potvrđena. Rezultati i izbor ulaza za simulaciju
opisani su u odjeljku 5 [završnog izvještaja](FINAL_REPORT.md).

## 10. Zaštita prioritetne zone na T3 (TASK-007, ADR-081, ADR-082)

**Pitanje (protokol, RQ-002):** može li agent naučiti da čuva prioritetno područje, i koliko to
košta u ukupnoj šteti? **H2:** prioritetna adaptacija smanjuje gubitke u zoni, uz moguće povećanje
ukupne štete.

**H2 je podržana za P u odnosu na K na B=2 i B=4.** Oba agenta vide istu sintetičku zonu.

**Kako smo to izveli (sve zapisano prije podataka, ADR-081):**
- **Zona.** U nasumično izabranom sektoru s odgovarajućim ćelijama bira se centar na putu
  vatre. Zonu čine gorive ćelije unutar poluprečnika od 8 ćelija, izvan početne opožarene
  površine. Oznaka zone ne mijenja širenje vatre.
- **Opažanje.** Oba agenta vide deset dodatnih obilježja zone, uključujući smjer i udaljenost.
  Početne težine tih ulaza su nula, pa oba modela prije dotreninga daju iste odluke kao v3.
- **Čisto poređenje:** P (zona vrijedi 10×) naspram K (isti agent, isti trening, zona vrijedi 1×),
  po 10 nezavisnih agenata.
- **Novi test skup T3:** 187 požara koje agenti nikad nisu vidjeli; prag ≥ 3 pp, Holm preko 2 testa.

[Gubitak zone](../../src/wildfire_rl/priority.py) dijeli štetu unutar zone brojem ćelija
zone koje bi izgorjele bez intervencije. Vrijednost 82,9% izražava prosječan omjer prema toj
referentnoj šteti. Manji rezultat znači bolju zaštitu zone.

**Rezultat (ADR-082):**

| | B=2 | B=4 |
|---|---:|---:|
| gubitak zone, K (težina 1) | 86,9% | 86,0% |
| gubitak zone, **P (težina 10)** | **82,9%** | **82,0%** |
| **P čuva više zone** | **+4,04 pp** [+2,38; +5,89] | **+4,00 pp** [+2,43; +5,73] |
| Holm p | 0,0002 | 0,0002 |
| požari gdje je P bolji / lošiji | 113 / 49 | 124 / 41 |
| agenti (od 10) gdje je P bolji | 10 | 10 |
| ukupno spašeno, P − K (95% interval) | −0,12 pp [−1,26; +1,03] | −0,18 pp [−1,25; +0,90] |

**Šta smo pokazali:**
1. **P je izgubio manje zone od K.** Sva tri unaprijed zadana uslova ispunjena su na oba
   budžeta. Razlika je išla u korist P za svih deset sjemena treninga.
2. **Ukupna spašena površina.** Oba intervala za P − K uključuju nulu. Podaci su u skladu
   i s manjim padom i s manjim porastom ukupnog spašenog udjela.
3. **Prva odluka.** P je prvu jedinicu usmjerio prema zoni u 30% slučajeva, K u 23%,
   a v3 u 19–20%.
4. **Sigurnost.** P i K nisu izgubili nijednu jedinicu. Razlika P − K u prosječnom broju
   bliskih susreta po epizodi iznosila je −0,005 na B=2 i −0,001 na B=4 (ADR-082).

**Poređenje s pravilom `toward_zone` je opisno.** Na B=2 pravilo je izgubilo 70,5% zone,
a P 82,9%. Pravilo je tako sačuvalo 12,4 pp više zone. Ukupni spašeni udio iznosio je 9,0%
za pravilo i 10,7% za P. Ta razlika nije statistički potvrđena.

[Izvještaj za T3](../../reports/synthetic/task-007-priority-v1.json) daje i raspodjelu učinka.
Medijan razlike K − P u gubitku zone bio je 0,69 pp na B=2 i 1,21 pp na B=4. Dio požara s
velikim dobitkom podiže prosjek na oko 4 pp.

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
