---
type: Decision Note
title: "TASK-055 — izbor platforme: `dispatch`, uz zapisano da je `timed` mjerno jači"
description: "Sva mjerenja timed naspram dispatch na jednom mjestu (faza B, TASK-053, dijagnostika radnog vremena, brzina) i razlog odluke tima za dispatch (ADR-070)."
status: stable
sources:
  - resource: /docs/specs/DECISION_RECORDS.md
  - resource: /reports/synthetic/ca-phase-b-comparison-v1.json
  - resource: /reports/synthetic/budget-response-check-v1.json
  - resource: /reports/synthetic/budget-response-descriptive-v1.json
  - resource: /reports/synthetic/timed-idle-carryover-diagnostic-v1.json
  - resource: /docs/research/DISPATCH_CONTROL_ENV.md
---
# Izbor platforme za studiju budžeta: `dispatch` (ADR-070)

Odluka tima, 2026-12-07. Platforma za TASK-051 (učenje i fine-tuning po budžetu) je
[`DispatchLineEnv`](DISPATCH_CONTROL_ENV.md) (`dispatch-line-v2`, PR #28, spojen u `main`).
Alternativa `timed` (`TimedLineEnv`, PR #26) nije spojena; PR ostaje otvoren kao rezerva.

## Šta modeli predstavljaju

- **`timed`:** linija se pojavljuje na 4 ćelije od fronta brzinom jedne ekipe tokom smjene
  od 12 h. Ekipa ne putuje, ne povlači se i nema sigurnosnih događaja.
- **`dispatch`:** prava native ekipa. Izlazi s mjesta okupljanja 2–4 km od vatre, putuje
  3 km/h, kopa brzinom koja zavisi od goriva i povlači se kad joj vatra priđe na 2 ćelije.
  Bliski susreti, povlačenja i gubici se bilježe.

Oba okruženja imaju isti oblik akcija (`Discrete(9)`), budžeta (B ∈ {0, 1, 2, 4} smjene),
opažanja (74 vrijednosti) i nagrade (naplaćeni spašeni udio). Razlika je samo u tome kako se
naredba izvrši.

## Sva mjerenja na jednom mjestu

Sve su fiksne politike na sintetičkim CA požarima; nema učenja ni stvarnih podataka.

| Mjerenje | `timed` | `dispatch` | Ko je jači | Izvor |
|---|---:|---:|---|---|
| Faza B, M1 `downwind` B4−B1 (59 malih požara) | +1,7 pp [+0,1; +3,8] | +1,2 pp [−0,04; +3,0] | `timed` (prošao pravilo) | ADR-065 |
| Faza B, headroom B=1 | 12,8 pp | 8,1 pp | `timed` | ADR-065 |
| Faza B, oracle B=1 | 19,9% | 10,8% | `timed` | ADR-065 |
| Faza B, sigurnost (izgubljene ekipe / bliski susreti) | nema modela | 0 / 153 | samo `dispatch` mjeri | ADR-065 |
| **TASK-053, R1 cross-seed B4−B1 (36 većih požara)** | **+12,4 pp [+5,8; +20,0]** | **+6,6 pp [+2,2; +12,2]** | `timed`; oba reaguju | ADR-068 i dopuna |
| TASK-053, medijan R1; +/−/0 | +1,0 pp; 25 / 3 / 8 | +0,1 pp; 20 / 2 / 14 | `timed` | ADR-068 dopuna |
| TASK-053, oracle B=1 / 2 / 4 (isti seed) | 28,2 / 41,5 / 45,5% | 9,8 / 15,7 / 19,4% | `timed` | ADR-068 dopuna |
| TASK-053, cross-seed B=1 / 2 / 4 | 2,8 / 12,0 / 15,1% | 0,8 / 5,1 / 7,3% | `timed` | ADR-068 dopuna |
| TASK-053, headroom na B=4 | 32,3 pp | 14,8 pp | `timed` | ADR-068 dopuna |
| TASK-053, upareno R1 `timed` − R1 `dispatch` | — | — | +5,8 pp [+1,8; +10,4] za `timed` | ADR-068 dopuna |
| Vrijeme po velikom požaru (cijeli oracle) | ~65 s | ~216 s | `timed` | ADR-068 dopuna |
| Okruženje: sekundi po epizodi / po odluci | 0,57 / 0,156 | 1,49 / 0,385 | `timed` (~2,5×) | ADR-066/069 dopune |
| Okruženje: CPU-sati za 100.000 odluka | ~4,3 | ~10,7 | `timed` | ADR-066/069 dopune |
| Model radnog vremena ekipe (dijagnostika reviewa) | prihvatljivost u fazi B zavisi od njega | ne odnosi se | `dispatch` robusniji | ADR-065 dopuna |

**Zaključak mjerenja:** `timed` je jači na svim mjernim osama. Ima oko dvostruko jači
signal budžeta, oko dvostruko veći prostor za učenje i oko 2,5× je brži. Na uzorku faze B
dvije platforme nisu razdvojive: `dispatch` je ispao za −0,04 pp donje granice M1. I prihvatljivost
`timed` u fazi B zavisi od nezapisanog detalja radnog vremena ekipe.

## Odluka i razlog

Tim bira **`dispatch`**:
1. **Reaguje na budžet.** Na većim požarima R1 je +6,6 pp, a donja granica +2,2 pp je iznad
   nule. Pitanje profesora (prilagodba budžetu) se na njemu može postaviti.
2. **Mnogo je realniji.** Ekipa putuje, kopa brzinom goriva, povlači se pred vatrom i ima
   mjerljive sigurnosne događaje. Rezultat učenja na njemu je bliži stvarnoj intervenciji, a
   isti model treba i za stvarne FEDS početke (TASK-052).
3. **Mjerna prednost `timed` je stvarna, ali dolazi iz pojednostavljenja.** Linija bez
   putovanja i povlačenja nastaje brže i bliže vatri, pa je efekat veći.

**Cijena odluke**, koju TASK-051 mora uzeti u obzir:
- slabiji signal: veći uzorak ili više seedova za istu snagu testa;
- ~2,5× skuplje računanje: 100.000 odluka ≈ 3,6 h na 3 radnika, bez vremena učenika;
- sigurnost se mora tretirati: nije u nagradi, pa je preregistracija mora zapisati
  ([checklista §7](TASK_051_PREREG_CHECKLIST.md)).

## Šta se mijenja i šta ostaje

- ADR-070 zamjenjuje izbor iz ADR-065 i zaključak ADR-067/068 da „TASK-051 ostaje na
  `timed`“. Brojke tih ADR-ova ostaju tačne i ne mijenjaju se.
- Historijski stringovi u zamrznutom planu
  (`configs/frozen/budget-response-check-v1.json`) i u izlazu `budget_response.py` ostaju kao
  zapis tadašnjeg pravila.
- ADR-066 (`timed-line`) nije na `main`-u; to je rupa u numeraciji. Trag su PR #26 i
  njegova grana.
- Faza 3 iz ADR-030 (ponovni trening na CA) se zatvara; zamjenjuje je TASK-051.
- Stavka checkliste o modelu radnog vremena `timed` ekipe se ne primjenjuje.
