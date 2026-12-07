---
type: Specification
title: "TASK-050 — timed platforma kao Gymnasium okruženje (timed-line-v2)"
description: "Ugovor okruženja TimedLineEnv: akcije, budžet, opažanje od 74 vrijednosti s historijom linija, nagrada, provjere reprodukcije ADR-065 i brzina; bez treninga."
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

## Ugovor `timed-line-v2`

*Dopuna 2026-12-07 (review):* v1 je imao 57 vrijednosti opažanja, bez historije. v2 dodaje
historiju linija i filter malih požara. Dinamika i nagrada se ne mijenjaju, pa svi testovi
reprodukcije i dalje prolaze bit za bit. ADR-066 i njegova dopuna opisuju razlog.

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
| Privilegovano | konačni no-op otisak služi samo za naplatu linije u nagradi; nije u opažanju (test podmetne drugi otisak i opažanje ostaje isto) |
| Filter slučajeva | `min_noop_new_cells` (podrazumijevano 0): slučaj s manjim no-op rastom se odbija već u konstruktoru, da nazivnik nagrade ne bude nekoliko ćelija (TASK-053 koristi 500) |
| Drugi seedovi širenja | isti požar s drugim seedom je novi slučaj: `budget_response.spread_variant(case, salt, k)` (PR #29), s vlastitom soli za trening i za ocjenu |

**Opažanje (74 vrijednosti, sve u [−3, 3]):**
- **10 globalnih:**
  - preostali i početni budžet;
  - indeks odluke;
  - vjetar iz prethodnog sata (brzina, sin i cos smjera);
  - vlaga;
  - log broja gorućih ćelija i log novog izgorjelog;
  - *(v2)* izgrađene ćelije linije do sada, `log1p(n) / log1p(200)`.
- **Po sektoru 8 vrijednosti** (8 × 8):
  - legalnost;
  - udio gorivih ćelija u liniji;
  - prosječne minute gradnje po ćeliji;
  - poravnanje sektora s vjetrom;
  - koliko je front ispred težišta izgorjelog u tom smjeru;
  - brzina širenja goriva iza linije;
  - *(v2)* broj smjena već poslanih u sektor / 4;
  - *(v2)* ćelije linije koje su te smjene izgradile, `min(log1p(n) / log1p(50), 3)`.

**Zašto historija (v2).** U TASK-053 najbolji plan za B=2 u 83% slučajeva koristi dva
različita sektora. Bez historije opažanje ne razlikuje „u ovom sektoru je već linija“ od
„ništa nije urađeno“. Geometrija sektora se računa ispred **trenutnog** fronta, pa postojeća
linija u njoj ne ostaje vidljiva. Zato v2 broji smjene i ćelije po sektoru. Smjena traje
tačno jedan prozor od 12 h, pa svaka nova ćelija pripada sektoru tog prozora. Okruženje to
provjerava u svakom koraku, a test na cijelim epizodama provjerava da zbir po sektorima
daje sve ćelije linije.

**Zašto nije `ChargedLedger` iz PR #22.** Nagrada se računa istom funkcijom
(`score_line_damage`) kao zamrznuti runner faze B, da povrat bude bit-identičan izvještaju
ADR-065. Provjere iz `ChargedLedger` postoje i ovdje: naplaćena šteta ne smije opasti, a
linija ne smije nestati.

Opažanje koristi **vjetar iz prethodnog sata**, isto kao fiksne politike faze B (P-08: bez
savršene informacije o trenutnom vremenu).

## Provjere (19 testova; prvih 10 napisanih prije modula, 9 dodato u reviewu 2026-12-07)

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
- **Dodato u reviewu (v2):**
  - raspored 10 + 8 × 8 i verzija ugovora;
  - historija počinje prazna, bilježi smjenu i ćelije samo u izabranom sektoru, a no-op
    prozor ne gradi ništa;
  - na cijelim epizodama zbir ćelija po sektorima jednak je svim ćelijama linije;
  - opažanje ne zavisi od privilegovanog no-op otiska;
  - `min_noop_new_cells` odbija premale slučajeve;
  - numpy cijeli brojevi u `reset` opcijama, `bool` se odbija;
  - `policy_view()` poslije kraja epizode se odbija;
  - vektorizovan rollout (`SyncVectorEnv`, 2 okruženja);
  - MaskablePPO smoke (16 koraka); bez `sb3_contrib` se preskače, kao u CI.

## Brzina okruženja (mjerenje reviewa 2026-12-07)

Mjereno skriptom [`measure_control_env_speed.py`](../../scripts/measure_control_env_speed.py):
3 veća požara iz TASK-053 (`phaseb-71000-30`, `phaseb-71001-19`, `phaseb-71003-19`),
B ∈ {1, 2, 4}, nasumične legalne akcije, 27 epizoda po okruženju (108 odluka). Mašina: Windows 11, Intel Core 11. generacije
(Family 6 Model 140), Python 3.11.9, jedan proces po okruženju (oba okruženja paralelno).

| | `timed` | `dispatch` |
|---|---:|---:|
| Prva epizoda slučaja (s no-op referencom) | 1,03 s | 1,93 s |
| Svaka sljedeća epizoda | 0,57 s | 1,49 s |
| Prosjek po odluci (4 odluke po epizodi) | 0,156 s | 0,385 s |
| CPU-sati za 100.000 odluka (jedan proces) | ~4,3 | ~10,7 |
| CPU-sati za 1.000.000 odluka (jedan proces) | ~43 | ~107 |

Na 3 radnika je vrijeme oko trećine: 100.000 odluka traje ~1,5 h (`timed`) ili ~3,6 h
(`dispatch`). Procjena ne uključuje vrijeme učenika (npr. PPO update) ni ocjenu. Ovo je
grubo mjerenje za plan računanja, ne preregistrovan ishod.

## Šta ostaje za naredne korake

- **TASK-051:** preregistrovan sintetički pilot učenja i fine-tuninga po budžetu. Prema
  ADR-068 (TASK-053), uzorak treba no-op rast ≥ 500 ćelija, a ocjena drugi seed širenja; na
  takvim požarima `timed` reaguje na budžet (R1 +12,4 pp [+5,8; +20,0]). Šta plan mora
  fiksirati: [checklista](TASK_051_PREREG_CHECKLIST.md).
- **Radno vrijeme ekipe** (dopuna 2026-12-07): korak gradnje je kopija zamrznutog runnera, pa
  i ovdje ekipa čuva minute koje ne iskoristi dok čeka novo sidrenje i troši ih kasnije
  (najviše 12 h rada po smjeni). Dijagnostika u PR #25 pokazuje da se prosjeci gotovo ne
  mijenjaju ako se te minute gube, ali pojedine epizode da (do 35 pp), a prihvatljivost
  `timed` u fazi B zavisi od toga (dopuna ADR-065). Ponašanje je zadržano radi bit-pariteta
  s ADR-065/068; promjenu bi zapisala preregistracija TASK-051.
- **TASK-052:** builder za stvarne FEDS TRAIN slučajeve. Mora ispuniti uslove ADR-065:
  - jedan faktor vjetra (0,1, kao SimFire gate i bridge);
  - isti CRN seed za sva poređenja;
  - isti raster i indeksiranje ćelija.

  Ulazi su na Harunovom računaru.
- **TASK-007:** prvo jedno pravilo za urbano gorivo (P-11), pa težinska metrika kao
  sekundarni ishod.

Zamrznuti modul `ca_phase_b.py` nije mijenjan. Okruženje ponovo koristi njegove funkcije, a
korak gradnje je doslovna kopija, što test reprodukcije provjerava.
