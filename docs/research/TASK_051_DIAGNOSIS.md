---
type: Research Note
title: "TASK-051 — zašto PPO na `dispatch` platformi ne nadmašuje slučajni izbor (dijagnoza, 2026-12-09)"
description: "Dijagnoza na 120 TRAIN slučajeva (39 požara, B=2): agent je naučio najbolji fiksni sektor; zadatak skoro nema naučivog signala jer ekipe grade malo linije, a ishod određuje neopaženi seed širenja."
status: current
sources:
  - resource: /reports/synthetic/task-051-diagnosis-v1.json
  - resource: /scripts/task051_diagnose.py
  - resource: /scripts/task051_diagnose_analysis.py
  - resource: /scripts/task051_linecells.py
  - resource: /reports/synthetic/task-051-learncheck-v1.json
  - resource: /reports/synthetic/task-051-tuning-v1.json
---
# TASK-051: dijagnoza

Mjereno samo na TRAIN slučajevima 0–119 (39 požara), na B=2
([izvještaj](../../reports/synthetic/task-051-diagnosis-v1.json)). Eval požari nisu korišteni.

## Nalaz

1. **Agent je naučio ono što se iz opažanja može naučiti.** K1 i K3 skoro uvijek šalju obje
   ekipe u `sector4` na odlukama 0 i 1. K3 je u 100% slučajeva identičan pravilu `sector4`.
   To je najbolji jedan sektor na ovom skupu (3,69%). Rano slanje (sati 0 i 12) je i najbolji
   tajming za `downwind` (3,17% naspram 1,1–2,1% za kasnije).
2. **„Slučajni izbor je bolji“ je šum.** Na 120 slučajeva K1 i K3 su +1,6–1,7 pp iznad slučajnog
   izbora, s intervalom po požarima [−0,9; +4,5]. Na slučajevima 60–119 (izbor iz ADR-073) bilo
   je obrnuto. Ni jedna razlika nije razlučiva od nule.
3. **Ekipe gotovo ne djeluju.** Dvije ekipe kroz dvije smjene od 12 h izgrade medijan 4 ćelije
   linije (prosjek 6,5; 0 na 9 od 60 slučajeva). Novi rast požara je medijan 1.386 ćelija, pa je
   linija ~0,3% rasta. Ekipa se povlači 54–101 puta po epizodi.
   - Medijan saved preko svih parova (pravilo, slučaj) je 0,0%.
   - 73% parova je ispod 0,5%; na 27,5% slučajeva ni najbolje pravilo ne spasi 1%.
   - 10% slučajeva nosi 48% ukupne koristi.
4. **Ishod određuje seed širenja, koji agent ne vidi.**
   - Varijante istog požara imaju **identično prvo opažanje** (100%).
   - Korelacija vrijednosti 9 pravila između varijanti je 0,03.
   - Najbolje pravilo se ne prenosi ni između polovina požara: `sector4` je najbolji na jednoj
     polovini, a na drugoj daje 2,6%, gdje je `downwind` 3,8%.
5. **Ni opažanje ne pomaže.** kNN iz prvog opažanja, s ocjenom bez požara na kojem se bira, daje
   2,31%, što je slučajni nivo (2,11%). 29 od 74 vrijednosti je konstantno na prvoj odluci.
6. **Uzrok nije učenik.** Zamrznute postavke (ADR-072) se nisu pomjerale; podešene (ADR-073) jesu
   i konvergiraju na najbolju konstantnu akciju. Bolja od toga nije naučiva iz ovog opažanja.

## Posljedica

- Na ovoj postavci C1 (≥ 1 pp iznad `downwind` i najboljeg fiksnog) praktično nije dostižan.
- C2 (fine-tune po B) mjerio bi razlike reda šuma.
- Uzrok je u zadatku, ne u učeniku: ekipe imaju premalo uticaja na veličinu požara, a dobar
  izbor zavisi od neopaženog seeda širenja.
- Svaka nova postavka TASK-051 traži novi ADR prije treninga.
