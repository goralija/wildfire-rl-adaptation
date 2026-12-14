---
type: Experiment Plan
title: "TASK-051 — plan učenja i fine-tuninga po budžetu na `dispatch` platformi (zamrznut, ADR-072)"
description: "Preregistracija TASK-051: ciljevi C1–C3, poređenja i kontrola, uzorak i seedovi, učenik, statistika, pragovi i računanje; zamrznuto 2026-12-08 (ADR-072) poslije timing pilota, prije treninga."
status: current
sources:
  - resource: /configs/frozen/task-051-budget-learning-v1.json
  - resource: /scripts/run_task051_budget_learning.py
  - resource: /src/wildfire_rl/budget_learning.py
  - resource: /tests/test_budget_learning.py
  - resource: /docs/research/TASK_051_PREREG_CHECKLIST.md
  - resource: /docs/research/PLATFORM_CHOICE.md
  - resource: /docs/research/DISPATCH_CONTROL_ENV.md
  - resource: /docs/research/BUDGET_RESPONSE_CHECK.md
  - resource: /src/wildfire_rl/dispatch_control.py
  - resource: /src/wildfire_rl/budget_response.py
  - resource: /src/wildfire_rl/common_control_rl.py
  - resource: /docs/specs/DECISION_RECORDS.md
---
# TASK-051: plan učenja i fine-tuninga po budžetu

Stanje 2026-12-08: **zamrznuto (ADR-072)**, prije ijednog treninga i ishoda. Zapis je
[`configs/frozen/task-051-budget-learning-v1.json`](../../configs/frozen/task-051-budget-learning-v1.json)
(sha256 `ef29c0bf…`), a runner ga provjerava prema konstantama u testiranom kodu. Vrijednosti
označene s **[odobrava tim]** odobrio je korisnik 2026-12-07: 20.000 i 5.000 odluka, 0,25
bliskih susreta. Granica računanja je poslije pilota podignuta na 40 h (vidi
[zamrznuto](#zamrznuto-2026-12-08-adr-072)). Tekst ispod je plan kako je predložen (ADR-071).

## Pitanje

Pitanje profesora: **da li fine-tuning RL agenta za zadani budžet B pomaže** u odnosu na isti
agent bez fine-tuninga i u odnosu na jednostavna pravila? Platforma je `dispatch`
(`DispatchLineEnv`, `dispatch-line-v2`, ADR-069/070). Pozitivan i negativan ishod su jednako
validni.

## Ciljevi i hipoteze

| Cilj | Hipoteza | Poređenje (upareno po požaru) | Uloga |
|---|---|---|---|
| **C1** osnova | Osnovni agent treniran na B=2 spašava više od pravila | osnova − `downwind`, B=2; osnova − najbolji fiksni sektor, B=2 | 2 primarna testa |
| **C2** fine-tuning (pitanje profesora) | Fine-tune na ciljni B spašava više od istog agenta bez fine-tuninga | ft(B) − osnova(B), za B ∈ {1, 4} | 2 primarna testa |
| **C2k** kontrola | Dobitak nije samo „više treninga“ | ft(B) − kontrola(B), za B ∈ {1, 4} | 2 primarna testa |
| **C3** sigurnost | Agent nije manje siguran od pravila | bliski susreti i izgubljene ekipe po epizodi: agent − `downwind`, isti B | uslov prihvatanja |

Definicije:
- **Osnova:** MaskablePPO treniran na B=2. B je u opažanju, pa se ista osnova ocjenjuje i na
  B=1 i B=4.
- **ft(B):** osnova, dodatno trenirana S_ft odluka na ciljnom B.
- **Kontrola:** osnova, dodatno trenirana istih S_ft odluka, ali na B=2 (isti dizajn kao
  ADR-030 §4). Jedna kontrola po seedu služi za oba ciljna B.
- **Najbolji fiksni sektor:** izabran **samo na trening požarima**, posebno za svaki B, od
  `sector0`–`sector7` i `downwind`. Isti izbor se primjenjuje na požare za ocjenu.
- **Oracle** (najbolji fiksni plan po požaru, na istom seedu) se prijavljuje samo kao gornja
  granica. Pristrasan je naviše (ADR-068).
- Sekundarno, bez odluke: sve politike na svim B ∈ {1, 2, 4}, te razlika B4 − B1 za svaku.

## Primarna metrika i statistika

- **Metrika:** naplaćeni spašeni udio, tj. povrat epizode (`charged_saved_fraction`). Isti
  je kao u fazi B i TASK-053.
- **Jedinica:** požar za ocjenu, uparen između politika (isti požar, isti seed širenja).
  Učenik ima 10 seedova treninga; vrijednost agenta na požaru je prosjek preko seedova.
- **Test:** upareni sign-flip test po požarima za svaki od 6 primarnih testova, s Holm
  korekcijom preko svih 6 (kao ADR-030 §4).
- **Interval:** dvonivojski bootstrap (seed treninga × požar), 10.000 uzoraka, seed 0, 95%.
- **Uvijek prijaviti:** prosjek, medijan i broj pozitivnih, negativnih i nultih razlika; rezultat
  bez najvećeg požara; razliku između seedova treninga (min i max preko 10 seedova).
- **Prag „pomaže“ za svaki primarni test:** Holm-korigovan p < 0,05 **i** prosjek ≥ 1 pp
  **i** donja granica bootstrap intervala > 0. Inače „nije pokazano“.
- **Glavni zaključak C2:** „fine-tuning pomaže na B“ samo ako prođu oba testa za taj B:
  ft − osnova i ft − kontrola.
- **C3, neinferiornost (ADR-030 §5):** za svaki agent i B, prosjek bliskih susreta i izgubljenih
  ekipa po epizodi nije veći od `downwind` na istom B. Gornja granica 95% intervala razlike
  mora biti ≤ 0,25 bliskih susreta po epizodi **[odobrava tim]**. Gubitaka ekipa: 0 više od
  `downwind`. Agent koji ne prođe C3 ne smije se proglasiti boljim ni kad prođe C1/C2.
- Nagrada ostaje ista (bez kazne za sigurnost), radi bit-pariteta sa zamrznutim runnerom i
  izvještajima ADR-065/068. Sigurnost je uslov prihvatanja, ne dio nagrade.

## Uzorak požara i seedovi

- **Generator:** `budget_response.make_large_case(seed, max_attempts=32)`, 256×256, vjetar 0,1,
  no-op rast ≥ 500 ćelija, isto kao TASK-053.
- **Trening požari:** seedovi **72000–72199**. **Požari za ocjenu:** seedovi **73000–73099**.
  Oba opsega su disjunktna od svih korištenih: 0–255, ≥ 1.000.000, 69990–69992, 70000–70059,
  70990–70995 i 71000–71059. U TASK-053 je prihvaćeno 36 od 60 seedova, pa se očekuje oko 120
  trening i 60 požara za ocjenu.
- **Seedovi širenja:** samo preko `spread_variant`. Originalni seed širenja požara se ne
  koristi ni za trening ni za ocjenu.
  - trening: sol `TASK051-train`, k ∈ {0, 1, 2, 3};
  - ocjena: sol `TASK051-eval`, k ∈ {0, 1}.
- **Prag rasta na svakom seedu:** okruženje se gradi sa `min_noop_new_cells=500`. Varijanta
  koja raste manje se isključuje i bilježi, bez zamjene (ADR-068 dopuna).
- Najbolji fiksni sektor se bira na trening požarima i trening varijantama.
- Uzorak se gradi deterministički, prije ijednog treninga, a lista slučajeva se upisuje u
  izvještaj.

## Učenik

- **MaskablePPO** (`sb3_contrib` 2.9.2, `stable_baselines3` 2.9.2, `torch` 2.15.0 CPU). Na
  Windowsu je provjereno 2026-12-07: postojeći smoke test na `DispatchLineEnv` prolazi u
  `.local/rl-venv`. Freeze je u `requirements/rl-windows-py311.freeze.txt`; macOS freeze ostaje
  rezerva. Numpy action-value učenik (ADR-059–062) traži opažanje od 536 vrijednosti i ne
  koristi se.
- **Postavke:** polazne iz `common_control_rl.PPO_SETTINGS` (n_steps 16, batch 16, 2 epohe,
  lr 1e-4, gamma 1, gae_lambda 1, clip 0,1, ent 0,001, target_kl 0,03), mreža 64×64.
  Epizoda ima tačno 4 odluke, pa gamma 1 odgovara povratu iz ADR-065.
- **10 seedova treninga** (ADR-030), isti za osnovu, fine-tune i kontrolu.
- **Dužine [odobrava tim, poslije timing pilota]:** prijedlog S_base = 20.000 odluka (5.000
  epizoda) i S_ft = 5.000 odluka.
- Trening epizode uzorkuju požar i varijantu uniformno; budžet je fiksan po fazi (osnova B=2,
  ft ciljni B, kontrola B=2).

## Računanje

Mjereno: `dispatch` ~0,385 s po odluci i ~1,49 s po epizodi na ovom računaru
([brzina](DISPATCH_CONTROL_ENV.md)), bez vremena učenika.

| Dio | Odluke ili epizode | CPU-sati (bez učenika) |
|---|---:|---:|
| Osnova: 10 × 20.000 odluka | 200.000 | ~21 |
| Fine-tune: 10 × 2 × 5.000 | 100.000 | ~11 |
| Kontrola: 10 × 5.000 | 50.000 | ~5 |
| Izbor sektora: 9 pravila × 3 B na ~120 trening požara × 4 varijante | ~13.000 epizoda | ~5,4 |
| Ocjena: ~60 požara × 2 varijante × 97 kombinacija politike i B | ~11.600 epizoda | ~4,8 |
| **Ukupno** | | **~47, oko 16 h na 3 radnika, plus učenik** |

- Najviše 4 procesa (3 radnika i koordinator), niži prioritet, uz najavu trajanja; bez
  plaćenog i cloud računanja.
- **Gornja granica [odobrava tim]:** prijedlog je ≤ 30 h ukupno na 3 radnika. Ako timing pilot
  pokaže više, dužine se skraćuju **prije** freeza.

## Redoslijed rada (svaki korak commit, ishodi tek na kraju)

1. Testovi prije koda:
   - uzorak je deterministički i disjunktan, prag važi na svakoj varijanti;
   - runner ne dira VALIDATION ni TEST;
   - checkpointi su hash-provjereni (`common_control_rl.save_policy_arrays` s ugovorom
     `dispatch-line-v2`);
   - ocjena osnove i pravila na istim parovima (požar, varijanta).
2. Runner `scripts/run_task051_budget_learning.py` s režimom pilota.
3. **Timing pilot:** samo vrijeme, na odvojenim seedovima (npr. 72990–72992), ishodi se
   odbacuju prije upisa.
4. Tim odobrava dužine i granicu računanja. Zatim freeze JSON + ADR (plan prije ishoda).
5. Run, pa izvještaj `reports/synthetic/task-051-budget-learning-v1.json` i ADR s rezultatom.

## Šta ostaje zatvoreno i granice

- VALIDATION i TEST 2024 se ne otvaraju. Nema FEDS podataka; stvarni početci su TASK-052.
- Rezultat važi za sintetički CA i skriptovanog vođu ekipe. Nije dokaz o stvarnom gašenju.
- Ako C1 ne prođe, C2 i dalje odgovara na pitanje profesora, ali uz ogradu da osnova nije
  bolja od pravila.

## Zamrznuto 2026-12-08 (ADR-072)

**Timing pilot (samo vrijeme).** Seedovi 72990–72992 s posebnim solima; ishodi se odbacuju u
radnicima prije upisa. Kad rade 3 radnika istovremeno, niži prioritet:

| Dio | Vrijeme |
|---|---:|
| Trening | 0,73 s po odluci |
| Ocjena (agent ili pravilo) | 2,7 s po epizodi |
| Oracle | 442 s po požaru (102 epizode) |

Prvi pilot se preklopio s drugim lokalnim poslovima (testovi, obrada podataka) i dao je
1,58 s po odluci. Odbačen je i ponovljen na mirnom računaru.

**Računanje po pilotu**, uz ~120 prihvaćenih požara (stopa iz TASK-053, 36 od 60):

| Dio | Radni sati |
|---|---:|
| Trening: 10 × (20.000 + 3 × 5.000) odluka | ~71 |
| Ocjena agenata: 10 seedova × 7 kombinacija × ~120 slučajeva | ~6 |
| Pravila: 9 × 3 B na ~600 slučajeva | ~12 |
| Oracle: ~120 slučajeva | ~15 |
| Uzorak i no-op reference | ~2 |
| **Ukupno** | **~106, oko 35 h na 3 radnika** |

Prijedlog ≤ 30 h ne bi stao uz sve dijelove. Korisnik je izabrao plan bez skraćenja, pa je
granica 40 h.

**Promjene prema prijedlogu, prije ishoda:**
- **Checkpointi:** MaskablePPO `.zip` sa sha256, a ne `save_policy_arrays` (`.npz`). Zip čuva
  stanje optimizatora za fine-tune, a `load_policy_arrays` pravi model s opažanjem od 536
  vrijednosti umjesto 74. Učitavanje ide tek poslije provjere hasha.
- **Rano gašenje:** kad se požar ugasi prije posljednje odluke, pravila igraju no-op, kao
  zamrznuti runner. Paritet je testiran na B ∈ {1, 2, 4}, uključujući takav požar.
- **Raspored:** posao po zadacima (osnova → fine-tune i kontrola → ocjena; pravila i oracle
  popunjavaju prazne radnike). Svaki zadatak se upisuje čim završi, pa se run nastavlja.
- Seedovi učenika su 0–9, posebno od seedova požara.

**Pokretanje** (tek kad korisnik kaže). Komanda se pokreće iz worktreea grane
`f/task-051-budget-learning`, s apsolutnim putanjama, jer worktree nema svoj `.local/` (`R` je
glavni klon):

```
R=/c/Users/Korisnik/Desktop/wildfire-rl-adaptation
PYTHONPATH=src $R/.local/rl-venv/Scripts/python.exe -u scripts/run_task051_budget_learning.py \
    --config configs/frozen/task-051-budget-learning-v1.json --out $R/.local/task-051/run-1 --workers 3
```

- Računar mora biti na struji (sleep na AC je isključen) i Windows Update pauziran.
- Za vrijeme runa nema teških paralelnih poslova.
- Prije punog runa ide provjera učenja: [dopuna ADR-072](../specs/DECISION_RECORDS.md). Ona
  pokreće `--only base-0,base-1,base-2` u isti direktorij, a puni run te poslove poslije
  preskače.
