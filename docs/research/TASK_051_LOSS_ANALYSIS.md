---
type: Research Note
title: "TASK-051 — gdje agent gubi od `downwind` na novim požarima (opisno, 2026-12-12)"
description: "Post-hoc opisna analiza rezultata ADR-077: gubitak nose rijetki požari na kojima `downwind` pogađa vrlo dobro; agent u 75% slučajeva šalje prvu jedinicu u drugi, najčešće susjedni sektor. Bez novog testa i bez promjene zaključaka."
status: current
sources:
  - resource: /reports/synthetic/task-051-budget-learning-v1.json
  - resource: /scripts/task051_eval_actions.py
  - resource: /docs/research/TASK_051_DIAGNOSIS.md
---
# TASK-051: gdje agent gubi od `downwind` (opisno)

Ovo je **post-hoc i opisno**. Zaključci ADR-077 se ne mijenjaju, a ovdje se ne testira nova
hipoteza. Podaci:
- `.local/task-051/run-3/rows.json`: sve epizode punog runa, osnova na B=2, 10 seedova, 56 eval
  požara s razlikom;
- ponovljene odluke osnove za seedove 0–2 i `downwind` na svih 95 eval slučajeva
  (`scripts/task051_eval_actions.py`).

## Gubitak nose rijetki požari

| | Vrijednost |
|---|---:|
| prosjek agent − `downwind` (B=2) | −1,65 pp |
| medijan | +0,37 pp |
| 5 najgorih požara nose | 58% svih gubitaka |
| prosjek bez 3 / 5 najgora požara | +0,2 / +0,9 pp |

Po tome koliko dobro `downwind` radi na požaru:

| `downwind` spasi | Požara | Agent − `downwind` | Agent bolji / lošiji |
|---|---:|---:|---|
| < 5% | 20 | +2,9 pp | 16 / 4 |
| 5–15% | 17 | +0,9 pp | 10 / 7 |
| 15–30% | 7 | −3,9 pp | 2 / 5 |
| ≥ 30% | 9 | −18,0 pp | 0 / 9 |

Ograda: grupisanje po ishodu jedne politike dijelom samo pravi razliku (regresija ka sredini).
Tabela pokazuje obrazac, ne dokaz.

## Šta agent radi drugačije (seedovi 0–2, 285 epizoda)

- Agent uvijek šalje obje jedinice odmah, u 0 h i u 12 h, kao i `downwind`.

| | Udio | Agent − `downwind` |
|---|---:|---|
| obje jedinice kao `downwind` | 8% | 0 |
| prva kao `downwind`, druga drugačije | 16% | −1,1 pp (19 bolje, 17 gore) |
| prva jedinica drugdje | 75% | −1,4 pp (104 bolje, 96 gore) |

- Kad se druga jedinica razlikuje, to je najčešće **susjedni sektor**: 139 od 202 slučaja.

## Tumačenje

- **Prva odluka:** provjera signala (ADR-074) je pokazala da prva odluka u 0 h nema naučivu
  prednost nad `downwind`; naučiva je samo druga, u 12 h. Agent ipak u 75% slučajeva mijenja
  prvu odluku, najčešće za jedan sektor.
- **Šta je naučio:** politiku „pored `downwind`“, koja na novim požarima pobjeđuje otprilike
  jednako često koliko gubi. Gubici su veliki baš na požarima gdje `downwind` pogađa tačno.
- **Zašto se prednost nije prenijela:** prednost iz provjere učenja (trening požari) dolazi
  dijelom od prilagođavanja prve odluke tim požarima.
- **Moguća sljedeća hipoteza** (nije testirana i traži novi preregistrovani plan): prva jedinica
  po `downwind`, a agent uči samo drugu odluku. To bi ciljalo jedini dio za koji je provjera
  signala pokazala naučiv signal.
