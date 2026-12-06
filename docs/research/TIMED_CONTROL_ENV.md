---
type: Specification
title: "TASK-050 — timed platforma kao Gymnasium okruženje (timed-line-v1)"
description: "Ugovor okruženja TimedLineEnv: akcije, budžet, opažanje od 57 vrijednosti, nagrada i provjere reprodukcije ADR-065; bez treninga."
status: stable
sources:
  - resource: /src/wildfire_rl/timed_control.py
  - resource: /tests/test_timed_control.py
  - resource: /src/wildfire_rl/ca_phase_b.py
  - resource: /docs/research/CA_PHASE_B_COMPARISON.md
---
# TASK-050: `timed` platforma za učenje i studiju budžeta

Stanje 2026-12-06, ADR-066. ADR-065 je izabrao varijantu `timed` kao platformu za studiju
budžeta. Ovaj korak je pretvara u standardno Gymnasium okruženje, da je mogu koristiti
učenici (action-value selektor, MaskablePPO) i fiksne politike pod istim ugovorom.
**Nema treninga ni novog eksperimenta.**

Ovo je **alternativa A** za TASK-050 (PR #26). Alternativa B je `DispatchLineEnv` (PR #28,
ADR-069), s pravom native ekipom. Oba PR-a su bazirana na #29 (TASK-053) i tim spaja tačno
jedan; plan je u [HANDOFF](../../HANDOFF.md).

## Ugovor `timed-line-v1`

| Dio | Definicija |
|---|---|
| Epizoda | jedan `LineCase` (teren, početak, satno vrijeme, CRN seed); 4 odluke u 0/12/24/36 h; posljednji prozor uključuje 12 h repa, ukupno 60 h |
| Budžet | B ∈ {0, 1, 2, 4} smjena; bira se u `reset(options={"budget": B})` ili nasumično iz `budgets` |
| Akcija | `Discrete(9)`: 0 = no-op, k = početak smjene u sektoru k−1 |
| Intervencija | 12 h rada jedne ekipe od 20 ljudi NWCG brzinom; bridge geometrija linije 4 ćelije ispred fronta; ponovno sidrenje u istom sektoru najviše jednom na sat (ADR-065) |
| Maska | no-op je uvijek legalan; sektor je legalan dok ima budžeta i ako linija ima bar jednu gorivu ćeliju |
| Nevažeća akcija | izvršava se kao no-op, uz trošak 0,01 (kao `CommonControlEnv`) |
| Nagrada odluke k | (no-op prirast u prozoru k − naplaćeni prirast agenta u prozoru k) / ukupan no-op rast |
| Povrat epizode | tačno udio spašenog s naplatom linije iz ADR-065 |
| Privilegovano | konačni no-op otisak služi samo za naplatu linije u nagradi; nije u opažanju |

**Opažanje (57 vrijednosti, sve u [−3, 3]):**
- **9 globalnih:**
  - preostali i početni budžet;
  - indeks odluke;
  - vjetar iz prethodnog sata (brzina, sin i cos smjera);
  - vlaga;
  - log broja gorućih ćelija i log novog izgorjelog.
- **Po sektoru 6 vrijednosti** (8 × 6):
  - legalnost;
  - udio gorivih ćelija u liniji;
  - prosječne minute gradnje po ćeliji;
  - poravnanje sektora s vjetrom;
  - koliko je front ispred težišta izgorjelog u tom smjeru;
  - brzina širenja goriva iza linije.

Opažanje koristi **vjetar iz prethodnog sata**, isto kao fiksne politike faze B (P-08: bez
savršene informacije o trenutnom vremenu).

## Provjere (10 testova, napisanih prije modula)

- **Reprodukcija zamrznutog runnera:** 2 slučaja × B {1, 2, 4} × 3 politike daju
  bit-identične maske linije i izgorjelog. Povrat je jednak `charged_saved_fraction` na
  12 decimala, a naplaćena šteta je identična.
- **Reprodukcija commitovanog izvještaja ADR-065:** seed 70000 (256×256), `downwind` za
  B = 1, 2, 4 daje iste udjele kao `ca-phase-b-comparison-v1.json`.
- **Ostale provjere:**
  - no-op ima povrat 0 i simulira 60 h;
  - budžet se troši jednom po liniji;
  - maska bez budžeta ostavlja samo no-op;
  - nevažeća akcija se izvršava kao no-op i košta 0,01;
  - reset je determinističan i validira opcije;
  - nasumičan reset uzorkuje slučajeve i budžete;
  - korak poslije kraja se odbija;
  - Gymnasium `check_env` prolazi.

## Šta ostaje za naredne korake

- **TASK-051:** preregistrovan sintetički pilot učenja i fine-tuninga po budžetu. Prema
  ADR-068 (TASK-053), uzorak treba no-op rast ≥ 500 ćelija, a ocjena drugi seed širenja; na
  takvim požarima `timed` reaguje na budžet (R1 +12,4 pp [+5,8; +20,0]).
- **TASK-052:** builder za stvarne FEDS TRAIN slučajeve. Mora ispuniti uslove ADR-065:
  - jedan faktor vjetra (0,1, kao SimFire gate i bridge);
  - isti CRN seed za sva poređenja;
  - isti raster i indeksiranje ćelija.

  Ulazi su na Harunovom računaru.
- **TASK-007:** prvo jedno pravilo za urbano gorivo (P-11), pa težinska metrika kao
  sekundarni ishod.

Zamrznuti modul `ca_phase_b.py` nije mijenjan. Okruženje ponovo koristi njegove funkcije, a
korak gradnje je doslovna kopija, što test reprodukcije provjerava.
