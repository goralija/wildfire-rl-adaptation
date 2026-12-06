---
type: Experiment Plan
title: "TASK-053 — da li budžet uopšte djeluje na izabranoj platformi"
description: "Preregistrovana provjera prije TASK-051: na većim sintetičkim požarima, da li najbolji plan s više smjena spasi mjerljivo više, i da li se taj dobitak prenosi na drugi seed širenja; plan, rezultat i odluka."
status: draft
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
