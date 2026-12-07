---
type: Experiment Plan
title: "TASK-053 — da li budžet uopšte djeluje na izabranoj platformi"
description: "Preregistrovana provjera prije TASK-051: na većim sintetičkim požarima, da li najbolji plan s više smjena spasi mjerljivo više, i da li se taj dobitak prenosi na drugi seed širenja; plan, rezultat i odluka."
status: stable
sources:
  - resource: /configs/frozen/budget-response-check-v1.json
  - resource: /src/wildfire_rl/budget_response.py
  - resource: /tests/test_budget_response.py
  - resource: /scripts/run_budget_response_check.py
  - resource: /docs/research/CA_PHASE_B_COMPARISON.md
---
# TASK-053: da li budžet uopšte djeluje

## Plan prije ishoda — 2026-12-06, ADR-067

### Zašto

ADR-065 je, po pravilu iz ADR-064, izabrao `timed` za platformu studije budžeta. Iz istog
[izvještaja](../../reports/synthetic/ca-phase-b-comparison-v1.json) se vidi da ni najbolji
fiksni sektor po požaru ne dobija mjerljivo više s 4 smjene nego s 1:

| Varijanta | Oracle B4−B1 | 95% interval |
|---|---:|---|
| `timed` | +0,46 pp | [−1,1; +2,1] |
| `dispatch` | +2,3 pp | [+0,3; +4,9] |

Pravilo ADR-064 je budžet mjerilo samo heuristikom `downwind`, a prostor za učenje samo pri
B=1. TASK-051 pita da li fine-tuning za zadani budžet pomaže. Ako najbolji plan ne reaguje na
budžet, odgovor je unaprijed „ne", a ne bismo znali da li je razlog agent ili okruženje.

Mogući razlozi slabog efekta (iz koda, pretpostavke):
- požari faze B su mali (medijan 110 ćelija no-op rasta);
- B=4 je jedna ekipa neprekidno 48 h, nikad više ekipa odjednom;
- jedna smjena sama ponovo sidri liniju u istom sektoru;
- oracle faze B je vidio samo „isti sektor u svakoj smjeni";
- ćelije linije se naplaćuju.

Ova provjera ne mijenja ADR-065. Ona je novi uslov prije TASK-051.

### Šta se mjeri

Zamrznuto u [configs/frozen/budget-response-check-v1.json](../../configs/frozen/budget-response-check-v1.json).

- **Uzorak:** sintetički požari iz native generatora (`make_synthetic_case`):
  - 256×256, vjetar 0,1, kao ADR-065;
  - no-op rast najmanje 500 ćelija, do 32 pokušaja po seedu;
  - seedovi 71000–71059, disjunktni od svih ranijih;
  - seed bez takvog požara se isključuje i bilježi, bez zamjene.
- **Varijante:**
  - prvo `timed`;
  - `dispatch` samo ako `timed` ne prođe, na istim seedovima;
  - `instant` se ne pokreće.
- **Planovi po budžetu:**
  - B=1: 8 sektora i `downwind`;
  - B=2: svih 64 uređenih parova sektora (smjena i ide u sektor i, čeka dok nije legalan) i
    `downwind`;
  - B=4: 8 fiksnih sektora, `downwind` i pohlepno produženje najboljeg para (treća i četvrta
    smjena jedna po jedna, „stani" je dozvoljeno).
  - Neiskorišten budžet je isto što i manji budžet, pa B=4 uvijek smije odigrati izbor za B=2.
- **Ishod:** isti kao u fazi B: netežinski udio spašenog s naplatom linije, prema no-opu s
  istim seedom na 60 h.

### Zašto plan na drugom seedu

Maksimum preko više kandidata je pristrasan naviše. Što više planova biraš, to više „sreće"
slučajnog širenja ulazi u najbolji rezultat, a B=4 ima više kandidata od B=1. Zato:
- najbolji plan za svaki budžet se bira na seedu širenja slučaja;
- isti plan se zatim odigra na drugom, determinističkom seedu istog požara
  (`with_other_seed`), prema no-opu tog seeda.

Tako se mjeri dobitak koji se prenosi na drugu realizaciju vatre, a to je ono što bi agent
mogao naučiti.

### Metrike i pravilo

| Oznaka | Metrika | Uloga |
|---|---|---|
| **R1** | cross-seed(B4) − cross-seed(B1), upareno, 95% bootstrap po slučajevima | **primarna** |
| R2 | cross-seed(B2) − cross-seed(B1) | sekundarna |
| — | oracle B4−B1 na istom seedu | samo prijava, pristrasna naviše |
| — | `downwind` B4−B1 | samo prijava (M1 iz ADR-064 na novom uzorku) |
| — | headroom na B=4, udio najboljih parova s dva sektora, dužina pohlepnog plana | opis |

**Pravilo:**
- Varijanta **reaguje na budžet** ako je donja granica R1 > 0 i R1 ≥ 2 pp.
- `timed` reaguje → TASK-051 ostaje na `timed`, s ovim filterom većih požara.
- `timed` ne reaguje → pokreće se `dispatch` na istim seedovima.
  - Reaguje samo `dispatch` → prijedlog timu u novom ADR-u da platforma bude `dispatch`.
  - Ne reaguje nijedna → negativan nalaz se zapisuje; varijanta s paralelnim ekipama traži
    poseban ADR.

### Pilot i resursi

- **Pilot:** 6 odvojenih seedova (70990–70995), samo vrijeme i no-op rast. Ishodi politika su
  odbačeni prije upisa i nisu gledani.
  - Svih 6 seedova je dalo požar od ≥ 500 ćelija (578–3.109), nijedan ne dodiruje rub.
  - Vrijeme po slučaju na jednom radniku: `timed` ~70 s, `dispatch` ~205 s.
- **Procjena:** 60 slučajeva na 3 radnika traje ~23 min (`timed`) i ~70 min (`dispatch`).
- **Resursi:** 3 radnika, niži prioritet procesa, 1 nit po procesu, bez plaćenog računanja.

### Granice

- Sintetički požari nisu stvarni. Ovo ispituje osobinu okruženja, ne efekat na terenu.
- Oracle je gornja granica za birača sektora, ne dokaz da ga učenik dostiže.
- Pohlepni B=4 plan je donja procjena iscrpnog optimuma.
- Smjene idu na najranije legalne odluke; namjerno odgađanje smjene se ne pretražuje.
- Jedan alternativni seed po slučaju.
- Nema FEDS podataka, VALIDATION-a, TEST-a 2024 ni treninga.

### Provjere prije mjerenja

15 testova u [`tests/test_budget_response.py`](../../tests/test_budget_response.py),
commitovanih prije modula:
- konstantan niz je identičan fiksnom sektoru iz faze B;
- niz čeka nelegalan sektor i ne preskače ga;
- neiskorišten budžet je identičan manjem budžetu;
- oracle raste s budžetom i pokriva fiksne sektore;
- cross-seed ponovo igra izabrani plan na drugom seedu;
- filter požara zavisi samo od no-op rasta;
- pravilo odluke.

Zamrznuti `ca_phase_b.py` nije mijenjan. Modul ne zavisi od okruženja TASK-050 ni TASK-054.

## Rezultat — 2026-12-06, ADR-068

[Kompaktan izvještaj](../../reports/synthetic/budget-response-check-v1.json) (kod `72624c7`,
plan `10e098bc…`). Pokrenut je samo `timed`, jer je prošao; `dispatch` se po pravilu ne pokreće.

**Porijeklo.** Prvi run je bio na commitu `eb993d2` (stara stacked grana, arhiva
`archive/task-053-first-run`). Nakon prestrukturiranja PR-ova (2026-12-06) isti zamrznuti plan
je ponovo pokrenut na `72624c7`. Sve brojke za svih 60 seedova su identične; razlikuju se samo
mjerenja vremena.

- **Uzorak:** 36 slučajeva, 3.608 epizoda, ~18 min na 3 radnika.
  - 24 od 60 seedova je isključeno, jer ni u 32 pokušaja nisu dali požar od 500 ćelija. Pilot
    (6/6 prihvaćeno) je to potcijenio. Pravilo zavisi samo od no-op rasta i nije mijenjano.
  - No-op rast: medijan 1.366 ćelija (534–4.482), nijedan dodir s rubom. To je ~12× veće od
    požara faze B (medijan 110).
  - *Ispravka 2026-12-07 (review):* ranije je ovdje pisalo 1.465 i ~13×. Skripta je za paran
    broj slučajeva uzimala gornji srednji element, a ne medijan. Polje
    `stages.timed.noop_new_cells.median` u commitovanom izvještaju još nosi 1.465, jer izvještaj
    nije regenerisan. Skripta je ispravljena (`growth_summary`), a test računa 1.366 iz
    per-case vrijednosti istog izvještaja. Nijedna druga brojka ni odluka se ne mijenja.

| Metrika (`timed`) | Vrijednost | 95% interval |
|---|---:|---|
| **R1** cross-seed B4 − B1 (primarna) | **+12,4 pp** | **[+5,8; +20,0]** |
| R2 cross-seed B2 − B1 | +9,2 pp | [+2,7; +16,7] |
| oracle B4 − B1, isti seed (pristrasno) | +17,4 pp | [+12,1; +23,2] |
| `downwind` B4 − B1 | +7,7 pp | [+3,2; +13,0] |
| oracle B=1 / 2 / 4, isti seed | 28,2 / 41,5 / 45,5% | |
| cross-seed B=1 / 2 / 4 | 2,8 / 12,0 / 15,1% | |
| headroom na B=4 | 32,3 pp | |
| najbolji par koristi dva različita sektora | 83% slučajeva | |
| dužina pohlepnog plana 2 / 3 / 4 smjene | 8 / 13 / 15 slučajeva | |

**Primjena pravila (mehanički):** donja granica R1 je +5,8 pp > 0, a R1 = +12,4 pp ≥ 2 pp.
`timed` **reaguje na budžet**. Izvještaj: `"choice": "timed"`. TASK-051 ostaje na `timed`,
s filterom no-op rasta ≥ 500 ćelija.

### Opisne provjere (nisu dio pravila)

- **Raspodjela:** R1 je pozitivan u 25 slučajeva, negativan u 3, a nula u 8.
  - **Medijan je samo +1,0 pp.** Prosjek nose požari na kojima dodatne smjene mnogo pomažu.
  - Bez bilo kojeg jednog slučaja R1 ostaje između +10,1 i +13,1 pp.
- **Najveći negativni slučaj:** u `phaseb-71051-0` (alternativni no-op rast 516 ćelija) plan je
  na drugom seedu −64% na svim budžetima, pa mu je R1 = 0. Bez njega R1 = +12,7 pp [+6,0; +20,4].
- **Mali nazivnik na drugom seedu:** prag od 500 ćelija važi samo za originalni seed. Na drugom
  seedu 6 od 36 slučajeva raste manje od 500 ćelija, a `phaseb-71040-29` samo 5 ćelija (tamo su
  sve cross-seed vrijednosti 0). TASK-051 zato treba prag primijeniti na svaki evaluirani seed.
- *Ispravka 2026-12-07 (review):* ranije je ova stavka −64% pripisivala slučaju s alternativnim
  no-op rastom ispod 100 ćelija. To je bio drugi slučaj; brojka +12,7 pp je ostala tačna.

### Šta rezultat znači (tumačenje)

- **Na većim požarima budžet djeluje i na `timed` platformi.** Slab efekat u ADR-065 dolazi
  uglavnom od malih požara i od oraclea koji je smio samo „isti sektor svaki put". Najbolji par
  u 83% slučajeva koristi dva različita sektora.
- **Važno upozorenje za učenje:** izbor sektora za B=1 se slabo prenosi na drugi seed širenja.
  - Na istom seedu najbolji sektor spašava 28,2%, a na drugom seedu samo 2,8%.
  - Dio „headrooma" je dakle sreća jedne realizacije vatre, a ne nešto što agent iz opažanja
    može naučiti. To važi i za headroom od 12,8 pp u ADR-065, koji je mjeren na istom seedu.
  - Planovi s više smjena se prenose bolje (15,1%), vjerovatno jer pokrivaju više mogućih
    pravaca.
- **Za TASK-051:**
  - uzorak treba uzeti s ovim filterom;
  - ocjenjivati treba na drugim seedovima širenja, ne samo na drugim požarima;
  - studija budžeta je smislena, ali je efekat jako različit od požara do požara (medijan 1 pp).
  - *Dopuna 2026-12-07 (review):* `budget_response.spread_variant(case, salt, k)` daje isti
    požar s drugim determinističkim seedom širenja. Funkcija odbija već potrošene „soli“
    (`TASK048-alt` iz faze B i TASK-053, `TASK040`), pa TASK-051 mora deklarisati svoje, npr.
    odvojene za trening i za ocjenu. Ime slučaja dobija `@sol:k`, pa se varijante u izvještajima
    ne miješaju.

### Granice rezultata

- Sintetički požari, oracle i fiksni planovi, bez učenja. Oracle nije dokaz da ga učenik dostiže.
- Uzorak je 36 velikih požara. 40% seedova je isključeno, pa je populacija „veliki požari iz
  ovog generatora".
- Statistika je opisna, bez korekcije za više poređenja. Nema FEDS podataka, VALIDATION-a ni TEST-a 2024.

## Naknadna opisna dopuna — plan prije pokretanja (2026-12-06)

Korisnik je, nakon rezultata ADR-068, pitao da li bi `dispatch` (ekipa putuje, gradi i povlači
se) bio bolja platforma od `timed`. `instant` je na korisnikov zahtjev izostavljen: nije
pokrenut i nijedan njegov ishod nije gledan. `dispatch` se mjeri na istih 36 slučajeva i istom
procedurom ([`run_budget_response_descriptive.py`](../../scripts/run_budget_response_descriptive.py)).

- Ovo je **naknadno i opisno**. Pravilo ADR-067 je već primijenjeno na `timed`, a ova dopuna ga
  ne mijenja.
- Promjena platforme bi tražila novi ADR i odluku tima.
- Prijavljuju se iste metrike kao za `timed`. Nema novog praga ni pravila.

### Rezultat dopune: `timed` naspram `dispatch` na istih 36 požara

[Izvještaj](../../reports/synthetic/budget-response-descriptive-v1.json); `dispatch` je trajao
42 min na 3 radnika u prvom runu, ~192 s po slučaju naspram ~65 s za `timed`.
Ponovljen na commitu `dbada1d` nakon prestrukturiranja PR-ova; sve brojke su identične prvom
runu na `ff57a16`, a razlikuje se samo vrijeme (~216 s po slučaju).

| Metrika | `timed` | `dispatch` |
|---|---:|---:|
| **R1** cross-seed B4 − B1 | **+12,4 pp [+5,8; +20,0]** | +6,6 pp [+2,2; +12,2] |
| R1 medijan; pozitivno / negativno / nula | +1,0 pp; 25 / 3 / 8 | +0,1 pp; 20 / 2 / 14 |
| R2 cross-seed B2 − B1 | +9,2 pp | +4,4 pp |
| oracle B=1 / 2 / 4, isti seed | 28,2 / 41,5 / 45,5% | 9,8 / 15,7 / 19,4% |
| cross-seed B=1 / 2 / 4 | 2,8 / 12,0 / 15,1% | 0,8 / 5,1 / 7,3% |
| `downwind` B4 − B1 | +7,7 pp | +1,3 pp |
| headroom na B=4 | 32,3 pp | 14,8 pp |
| najbolji par s dva sektora | 83% | 81% |

Upareno po slučaju, R1 `timed` − R1 `dispatch` iznosi +5,8 pp [+1,8; +10,4] (opisno).

**Tumačenje (opisno, ne mijenja ADR-068):**
- Obje varijante reaguju na budžet na velikim požarima.
- `dispatch` ima otprilike upola manji efekat i upola manji prostor za učenje, a ~3× je sporiji.
- Razlog je vjerovatno u modelu `dispatch`: ekipa prvo putuje i povlači se pred vatrom, pa
  realno gradi manje linije.
- Za učenje i studiju budžeta `timed` daje jači signal uz manju cijenu; `dispatch` je
  realističniji model intervencije.
- Sigurnosni događaji (bliski susreti) se u ovoj proceduri ne bilježe.
