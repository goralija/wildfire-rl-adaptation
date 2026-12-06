---
type: Specification
title: "TASK-054 — dispatch varijanta kao Gymnasium okruženje (dispatch-line-v1)"
description: "Ugovor okruženja DispatchLineEnv: isti ugovor akcija, budžeta, opažanja i nagrade kao timed-line-v1, ali s pravom native ekipom; provjere reprodukcije; bez treninga."
status: stable
sources:
  - resource: /src/wildfire_rl/dispatch_control.py
  - resource: /tests/test_dispatch_control.py
  - resource: /src/wildfire_rl/ca_phase_b.py
  - resource: /src/wildfire_rl/timed_control.py
  - resource: /docs/research/BUDGET_RESPONSE_CHECK.md
---
# TASK-054: `dispatch` platforma za učenje i završnu provjeru

Stanje 2026-12-06, ADR-069. Korisnik je tražio da i `dispatch` bude spreman kao okruženje,
da tim kroz review odluči između `timed` i `dispatch`. Plan merganja za oba izbora je u
[HANDOFF](../../HANDOFF.md). **Nema treninga ni novog eksperimenta.**

## Šta je isto kao `TimedLineEnv`

Isti ugovor akcija, budžeta, opažanja i nagrade:
- `Discrete(9)`: 0 = ništa, k = smjena ekipe u sektoru k−1;
- budžet B ∈ {0, 1, 2, 4}, odluke u 0/12/24/36 h, ukupno 60 h;
- opažanje od 57 vrijednosti, s vjetrom iz prethodnog sata;
- nagrada po prozoru, čiji je zbir tačno metrika faze B (udio spašenog s naplatom linije);
- nevažeća akcija se izvršava kao no-op i košta 0,01.

Na istom početku su opažanja oba okruženja identična (test). Zato se **ista politika može
ocijeniti na oba bez ikakve izmjene**. To je osnova za scenarij B: trening na `timed`,
završna provjera zaključane politike na `dispatch`.

## Šta je drugačije: kako se naredba izvrši

| | `timed` | `dispatch` |
|---|---|---|
| Gdje je ekipa na početku | odmah na liniji | 2–4 km izvan vatre, nasumičan ugao |
| Putovanje | ne | da, 3 km/h po prohodnim ćelijama |
| Napredak kopanja | prenosi se na sljedeću ćeliju | vezan za ćeliju; gubi se kad ekipa ode |
| Opasnost | ne postoji | povlačenje na 2 ćelije; bliski susret ili gubitak jedinice |
| Vođenje unutar smjene | nije potrebno | skriptovani vođa svake 2 min (ADR-064) |
| Ugašena vatra prije kraja | simulacija ide dalje | native epizoda staje; ostale odluke su samo no-op |
| `info` dodatno | — | `units_lost`, `close_calls`, `retreats`, `fire_out_early` |
| Vrijeme po velikom požaru (TASK-053) | ~65 s za ~100 epizoda | ~192 s |

Pod okruženjem je pravi native simulator (`SyntheticSuppressionEnv`, kroz
`ca_phase_b._DispatchEnv`). Fizika, brzine i povlačenje su native.

## Provjere (9 testova, napisanih prije modula)

- **Reprodukcija zamrznutog runnera:** 2 slučaja × B {1, 2, 4} × 3 politike daju bit-identične
  maske linije i izgorjelog i istu naplaćenu štetu. Povrat je jednak na 12 decimala, a
  izgubljene jedinice, bliski susreti i povlačenja su identični.
- **Reprodukcija izvještaja ADR-065:** seed 70000 (256×256), `downwind`, B = 1, 2, 4.
- **Isti prostori i isto početno opažanje kao `TimedLineEnv`.**
- **Ostale provjere:**
  - maske i budžet; nevažeća akcija;
  - no-op ima povrat 0;
  - determinizam i validacija reseta;
  - korak poslije kraja se odbija;
  - Gymnasium `check_env`.

## Granice i šta slijedi

- Opažanje namjerno ne sadrži stanje ekipe. Smjena traje koliko i razmak između odluka, pa
  u trenutku odluke nijedna ekipa nije aktivna. Nova ekipa se uvijek pojavi na novom mjestu
  okupljanja.
- Mjesto okupljanja je nasumično oko vatre, a vođa ekipe je skriptovana pretpostavka. Bolji
  vođa ili staging bliži sektoru bi vjerovatno povećali učinak.
- Sigurnost se samo prijavljuje; nije dio nagrade.
- Upotreba zavisi od odluke tima (scenariji A/B/C u [HANDOFF](../../HANDOFF.md)). TASK-051
  traži vlastitu preregistraciju.

Zamrznuti `ca_phase_b.py` i `timed_control.py` nisu mijenjani.
