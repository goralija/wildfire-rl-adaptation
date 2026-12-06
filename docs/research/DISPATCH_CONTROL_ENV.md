---
type: Specification
title: "TASK-054 — dispatch varijanta kao Gymnasium okruženje (dispatch-line-v1)"
description: "Ugovor okruženja DispatchLineEnv, alternative B za TASK-050: isti oblik akcija, budžeta, opažanja i nagrade kao platforma iz ADR-065, ali s pravom native ekipom; samostalan modul; provjere reprodukcije; bez treninga."
status: stable
sources:
  - resource: /src/wildfire_rl/dispatch_control.py
  - resource: /tests/test_dispatch_control.py
  - resource: /src/wildfire_rl/ca_phase_b.py
  - resource: /docs/research/BUDGET_RESPONSE_CHECK.md
---
# TASK-054: `dispatch` platforma (alternativa B za TASK-050)

Stanje 2026-12-06, ADR-069. Korisnik je tražio dva alternativna rješenja za okruženje
učenja (TASK-050), da tim kroz review izabere **jedno**:
- **A:** `TimedLineEnv` (PR #26, ADR-066): linija koju gradi jedna ekipa, bez putovanja;
- **B:** `DispatchLineEnv` (ovaj PR, #28): prava native ekipa koja putuje, gradi i povlači se.

Oba PR-a su bazirana direktno na #27 (TASK-053) i ne zavise jedan od drugog. Spaja se tačno
jedan. Plan je u [HANDOFF](../../HANDOFF.md). **Nema treninga ni novog eksperimenta.**

## Ugovor (`dispatch-line-v1`)

- `Discrete(9)`: 0 = ništa, k = smjena ekipe u sektoru k−1;
- budžet B ∈ {0, 1, 2, 4}, odluke u 0/12/24/36 h, ukupno 60 h;
- opažanje od 57 vrijednosti: 9 globalnih (budžet, odluka, vjetar iz prethodnog sata,
  vlaga, veličina vatre), zatim 6 po sektoru (legalnost, udio goriva, cijena kopanja,
  poravnanje s vjetrom, domet fronta, brzina ispred);
- nagrada po prozoru, čiji je zbir tačno metrika faze B (udio spašenog s naplatom linije);
- nevažeća akcija se izvršava kao no-op i košta 0,01.

Ovaj oblik je namjerno isti kao kod alternative A. Modul je ipak **samostalan**: zavisi samo
od zamrznutog `ca_phase_b.py` i ne uvozi `timed_control.py` (test to provjerava). Prije
razdvajanja je provjereno da su opažanja na 8 početaka (2 slučaja × 4 budžeta) bit-identična
opažanjima `TimedLineEnv`.

## Kako se naredba izvrši (razlika prema A)

| | A: `timed` | B: `dispatch` |
|---|---|---|
| Gdje je ekipa na početku | odmah na liniji | 2–4 km izvan vatre, nasumičan ugao |
| Putovanje | ne | da, 3 km/h po prohodnim ćelijama |
| Napredak kopanja | prenosi se na sljedeću ćeliju | vezan za ćeliju; gubi se kad ekipa ode |
| Opasnost | ne postoji | povlačenje na 2 ćelije; bliski susret ili gubitak jedinice |
| Vođenje unutar smjene | nije potrebno | skriptovani vođa svake 2 min (ADR-064) |
| Ugašena vatra prije kraja | simulacija ide dalje | native epizoda staje; ostale odluke su samo no-op |
| `info` dodatno | — | `units_lost`, `close_calls`, `retreats`, `fire_out_early` |
| Efekat budžeta, TASK-053 (R1) | +12,4 pp [+5,8; +20,0] | +6,6 pp [+2,2; +12,2], opisno |
| Vrijeme po velikom požaru (TASK-053) | ~65 s | ~192 s |

Pod okruženjem je pravi native simulator (`SyntheticSuppressionEnv`, kroz
`ca_phase_b._DispatchEnv`). Fizika, brzine i povlačenje su native.

## Provjere (10 testova; reprodukcijski testovi su napisani prije modula)

- **Reprodukcija zamrznutog runnera:** 2 slučaja × B {1, 2, 4} × 3 politike daju bit-identične
  maske linije i izgorjelog i istu naplaćenu štetu. Povrat je jednak na 12 decimala, a
  izgubljene jedinice, bliski susreti i povlačenja su identični.
- **Reprodukcija izvještaja ADR-065:** seed 70000 (256×256), `downwind`, B = 1, 2, 4.
- **Ugovor:** prostori, raspored opažanja (budžet, odluka, legalnost po sektoru odgovara
  maski) i samostalnost modula.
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
- Izbor B mijenja platformu iz ADR-065. Ako ga tim izabere, prije TASK-051 treba novi ADR
  koji to zapisuje. TASK-051 traži vlastitu preregistraciju.

Zamrznuti `ca_phase_b.py` nije mijenjan.
