---
type: Specification
title: "TASK-054 — dispatch varijanta kao Gymnasium okruženje (dispatch-line-v2)"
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

Obje varijante polazile su od PR-a #29 (TASK-053). Tim je 7. decembra izabrao
`dispatch` za TASK-051 i spojio PR #28 u `main` (ADR-070). Iako je `timed` postigao veći
spašeni udio, `dispatch` je reagovao na promjenu budžeta i modelirao putovanje ekipe.
[Poređenje platformi](PLATFORM_CHOICE.md) daje mjerenja i obrazloženje odluke.

## Koja verzija opažanja pripada kojem modelu

| Ugovor | Broj ulaza | Šta agent vidi |
| --- | ---: | --- |
| `dispatch-line-v2` | 74 | 10 globalnih obilježja i po 8 za svaki od 8 sektora |
| `dispatch-line-v3` | 82 | Osnovnih 74 i promjenu širenja od prethodne odluke u svakom sektoru |
| `dispatch-line-v3p` | 92 | Ulaze v3 i još 10 obilježja prioritetne zone za P i K |

U [okruženju](../../src/wildfire_rl/dispatch_control.py) opcija `trend_features` uključuje osam
dodatnih ulaza. [Plan v3](../../configs/frozen/task-051-budget-learning-v3.json) koristi tu opciju.
Za TASK-007 [proširenje modela](../../src/wildfire_rl/priority.py) postavlja početne težine
deset novih ulaza na nulu. P i K polaze od istog modela za svako sjeme i vide istu zonu.
[Plan za T3](../../configs/frozen/task-007-priority-v1.json) zadaje težinu 10 za P i 1 za K.

## Ugovor (`dispatch-line-v2`)

*Dopuna 2026-12-07 (review):* v1 je imao 57 vrijednosti opažanja, bez historije. v2 dodaje
historiju linija i filter malih požara, isto kao `timed-line-v2` u alternativi A. Dinamika i
nagrada se ne mijenjaju, pa svi testovi reprodukcije i dalje prolaze bit za bit. ADR-069 i
njegova dopuna opisuju razlog.

- `Discrete(9)`: 0 = ništa, k = smjena ekipe u sektoru k−1;
- budžet B ∈ {0, 1, 2, 4}, odluke u 0/12/24/36 h, ukupno 60 h;
- opažanje od 74 vrijednosti:
  - 10 globalnih: budžet, odluka, vjetar iz prethodnog sata, vlaga, veličina vatre i
    *(v2)* izgrađene ćelije linije do sada, `log1p(n) / log1p(200)`;
  - 8 po sektoru: legalnost, udio goriva, cijena kopanja, poravnanje s vjetrom, domet
    fronta, brzina ispred, *(v2)* broj smjena već poslanih u sektor / 4 i *(v2)* ćelije
    linije koje su te smjene izgradile, `min(log1p(n) / log1p(50), 3)`;
- nagrada po prozoru, čiji je zbir tačno metrika faze B (udio spašenog s naplatom linije);
- nevažeća akcija se izvršava kao no-op i košta 0,01;
- `min_noop_new_cells` (podrazumijevano 0): slučaj s manjim no-op rastom se odbija već u
  konstruktoru, da nazivnik nagrade ne bude nekoliko ćelija (TASK-053 koristi 500);
- drugi seed širenja je novi slučaj: `budget_response.spread_variant(case, salt, k)`
  (PR #29), s vlastitom soli za trening i za ocjenu.

**Zašto historija (v2).** U TASK-053 najbolji plan za B=2 koristi dva različita sektora u
81% slučajeva (`dispatch`, opisno). Bez historije opažanje ne razlikuje „u ovom sektoru je
već linija“ od „ništa nije urađeno“. Geometrija sektora se računa ispred **trenutnog**
fronta, pa postojeća linija u njoj ne ostaje vidljiva. Smjena traje tačno jedan prozor od
12 h, pa svaka nova ćelija pripada sektoru tog prozora. Okruženje to provjerava u svakom
koraku, a test na cijelim epizodama provjerava da zbir po sektorima daje sve ćelije linije.

Ovaj oblik je namjerno isti kao kod alternative A. Modul je ipak **samostalan**: zavisi samo
od zamrznutog `ca_phase_b.py` i ne uvozi `timed_control.py` (test to provjerava). Prije
razdvajanja (v1) je provjereno da su opažanja na 8 početaka (2 slučaja × 4 budžeta)
bit-identična opažanjima `TimedLineEnv`. Isti raspored znači da politika naučena na jednom
okruženju može biti ocijenjena na drugom bez promjene koda. Ne znači da osobine imaju isto
značenje: putovanje i polazište ekipe nisu u opažanju.

## Kako se naredba izvrši (razlika prema A)

| | A: `timed` | B: `dispatch` |
|---|---|---|
| Gdje je ekipa na početku | odmah na liniji | 2–4 km izvan vatre, nasumičan ugao |
| Putovanje | ne | da, 3 km/h po prohodnim ćelijama |
| Napredak kopanja | prenosi se na sljedeću ćeliju, i minute dok ekipa čeka novo sidrenje (dijagnostika u PR #25) | vezan za ćeliju; gubi se kad ekipa ode |
| Opasnost | ne postoji | povlačenje na 2 ćelije; bliski susret ili gubitak jedinice |
| Vođenje unutar smjene | nije potrebno | skriptovani vođa svake 2 min (ADR-064) |
| Ugašena vatra prije kraja | simulacija ide dalje | native epizoda staje; ostale odluke su samo no-op |
| `info` dodatno | — | `units_lost`, `close_calls`, `retreats`, `fire_out_early` |
| Efekat budžeta, TASK-053 (R1) | +12,4 pp [+5,8; +20,0] | +6,6 pp [+2,2; +12,2], opisno |
| Vrijeme po velikom požaru (TASK-053, cijeli oracle) | ~65 s | ~216 s (prvi run ~192 s) |

Pod okruženjem je pravi native simulator (`SyntheticSuppressionEnv`, kroz
`ca_phase_b._DispatchEnv`). Fizika, brzine i povlačenje su native.

## Provjere (20 testova; reprodukcijski testovi su napisani prije modula, 10 dodato u reviewu 2026-12-07)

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
- **Dodato u reviewu (v2):**
  - raspored 10 + 8 × 8 i verzija ugovora;
  - historija počinje prazna i bilježi smjenu i ćelije samo u izabranom sektoru;
  - na cijelim epizodama zbir ćelija po sektorima jednak je svim ćelijama linije;
  - opažanje ne zavisi od privilegovanog no-op otiska;
  - `min_noop_new_cells` odbija premale slučajeve;
  - nepoznata opcija i nasumičan reset (falili su u v1);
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

## Granice i šta slijedi

- Opažanje namjerno ne sadrži položaj ni putovanje ekipe. Smjena traje koliko i razmak
  između odluka. Prethodna ekipa odradi posljednji podkorak prije odluke, a oslobađa se na
  početku sljedećeg `step` (zato `info["units_active"]` u trenutku odluke može biti 1); poslije
  odluke više ne gradi. Nova ekipa se uvijek pojavi na novom, nasumičnom mjestu okupljanja,
  koje se izvlači tek pri slanju, pa ga ni stvarni planer ne bi znao unaprijed.
- Svaki `reset` pravi novo native okruženje, koje izračuna i svoj no-op rollout od 60 h, uz
  no-op koji okruženje čuva u kešu za nagradu. To je poznat trošak; ne mijenja se, jer bi
  promjena dirala zamrznuti `ca_phase_b._DispatchEnv`.
- Mjesto okupljanja je nasumično oko vatre, a vođa ekipe je skriptovana pretpostavka. Bolji
  vođa ili staging bliži sektoru bi vjerovatno povećali učinak.
- Sigurnost se samo prijavljuje; nije dio nagrade. Kako je trening tretira (kazna u nagradi,
  samo prijava ili uslov neinferiornosti), mora zapisati preregistracija TASK-051.
- Izbor B mijenja platformu iz ADR-065; to je zapisano u ADR-070. TASK-051 traži vlastitu preregistraciju; šta mora fiksirati:
  [checklista](TASK_051_PREREG_CHECKLIST.md).

Zamrznuti `ca_phase_b.py` nije mijenjan.
