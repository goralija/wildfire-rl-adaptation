---
type: Specification
title: "TASK-051 — šta preregistracija mora fiksirati (checklista, bez odluka)"
description: "Lista izbora koje plan TASK-051 mora zapisati prije koda i ishoda, ista za timed i dispatch okruženje; navodi postojeće alate i ograničenja, ne donosi odluke."
status: draft
sources:
  - resource: /docs/research/BUDGET_RESPONSE_CHECK.md
  - resource: /docs/research/CA_PHASE_B_COMPARISON.md
  - resource: /src/wildfire_rl/budget_response.py
  - resource: /docs/specs/DECISION_RECORDS.md
---
# TASK-051: checklista za preregistraciju

Stanje 2026-12-07 (review PR-ova #24–#29). Ovo **nije plan i ne donosi odluke**. Navodi šta
plan TASK-051 mora zapisati prije koda i prije ijednog ishoda, po pravilima projekta: plan se
zamrzava u `configs/frozen/` s hashom, a odluka ide u ADR. Lista je ista za oba okruženja,
`timed` (PR #26, ADR-066) i `dispatch` (PR #28, ADR-069). Tim bira jedno.

**Dopuna 2026-12-07:** tim je izabrao `dispatch` (ADR-070). Plan koji odgovara na ovu listu je
[TASK_051_PLAN](TASK_051_PLAN.md). Stavke samo za `timed` se ne primjenjuju, a §7 (sigurnost)
je obavezan.

## 1. Platforma

- [x] Koje okruženje: `TimedLineEnv` (`timed-line-v2`) ili `DispatchLineEnv` (`dispatch-line-v2`).
      Izabran je `dispatch` (ADR-070).
- [x] Ako je `dispatch`: novi ADR (ADR-070), jer ADR-065 je izabrao `timed`. Razlog zapisati, npr.
      realističnija ekipa, uz manji efekat budžeta u TASK-053 (R1 +6,6 naspram +12,4 pp).
- [ ] *(ne primjenjuje se, izabran je `dispatch`)* Ako je `timed`: model radnog vremena ekipe. Zamrznuti runner i okruženje čuvaju minute
      koje ekipa ne iskoristi i troše ih kasnije. Dijagnostika u PR #25 pokazuje da prosjeci
      ostaju gotovo isti, ali pojedine epizode se mijenjaju do 35 pp, a prihvatljivost
      `timed` u fazi B zavisi od toga (dopuna ADR-065). Opcije: zadržati (paritet s
      ADR-065/068) ili promijeniti uz novi ADR i nove reprodukcijske testove.
- [ ] Verzija ugovora u planu. Opažanje v2 (74 vrijednosti) je isto u oba okruženja, ali
      značenje osobina nije isto: kretanje i polazište `dispatch` ekipe nisu u opažanju.

## 2. Pitanje i poređenja

Pitanje profesora: da li fine-tuning za zadani budžet pomaže u odnosu na zamrznutog agenta
i heuristike. Plan mora navesti:
- [ ] budžet osnovnog treninga i budžete fine-tuninga;
- [ ] kontrolu: fine-tune iste dužine na budžetu osnovnog treninga. Bez nje se dobitak može
      pripisati samo dodatnom treningu (isti dizajn kao ADR-030 §4);
- [ ] fiksne politike: `downwind` i najbolji fiksni sektor izabran **samo na trening
      slučajevima**;
- [ ] oracle kao gornju granicu (samo prijava, pristrasan naviše na istom seedu, ADR-068);
- [ ] primarnu metriku i koji su testovi primarni, a koji sekundarni.

## 3. Učenik

- [ ] MaskablePPO ili numpy action-value (ADR-059–062).
  - MaskablePPO traži `torch` i `sb3_contrib`. Nisu instalirani u Windows `.venv` ni u CI.
    Zamrznuti RL environment postoji za macOS (`requirements/rl-macos-py312.freeze.txt`).
  - Okruženje u ovoj grani ima MaskablePPO smoke test, koji se bez `sb3` preskače (upisan u
    `tests/ci_expected_skips.txt`). Drugo okruženje u svom PR-u ima isti test.
- [ ] Hiperparametri, broj koraka i broj seedova treninga, zapisani prije pokretanja.
      ADR-030 je za SimFire tražio 10 seedova jer je varijansa između seedova dominirala.

## 4. Uzorak požara i seedovi

- [ ] Generator: `budget_response.make_large_case` (no-op rast ≥ 500 ćelija, do 32 pokušaja).
- [ ] Isti prag na **svakom** ocijenjenom seedu širenja, ne samo na originalnom. U TASK-053
      je 6 od 36 slučajeva na drugom seedu raslo manje od 500 ćelija, jedan samo 5.
      Okruženja to provjeravaju kroz `min_noop_new_cells`.
- [ ] Novi seedovi požara, disjunktni od već korištenih:
  - 0–255 (sintetičko prihvatanje);
  - ≥ 1.000.000 (raniji trening);
  - 69990–69992 i 70000–70059 (faza B);
  - 70990–70995 i 71000–71059 (TASK-053).
- [ ] Odvojeni požari za trening i za ocjenu.
- [ ] Seedovi širenja preko `budget_response.spread_variant(case, salt, k)`, s **vlastitim
      solima** za trening i za ocjenu. Funkcija odbija već potrošene soli (`TASK048-alt`,
      `TASK040`). Razlog: u TASK-053 najbolji B=1 sektor spašava 28,2% na istom seedu, a
      2,8% na drugom.

## 5. Statistika

- [ ] Jedinica bootstrapa (požar) i broj uzoraka.
- [ ] Uz prosjek obavezno prijaviti medijan i broj pozitivnih, negativnih i nultih razlika.
      U TASK-053 je prosjek +12,4 pp, a medijan +1,0 pp.
- [ ] Korekcija za više testova ako je primarnih testova više.
- [ ] Prag za „pomaže“ i za „ne pomaže“ zapisan prije ishoda.

## 6. Računanje

- [ ] Procjena trajanja iz izmjerene brzine okruženja: vidi sekciju o brzini u
      [specifikaciji okruženja ove grane](DISPATCH_CONTROL_ENV.md). Drugo okruženje ima isto
      mjerenje u svom PR-u.
- [ ] Najviše 4 procesa (3 radnika i koordinator), niži prioritet, uz najavu trajanja.
      Bez plaćenog i cloud računanja.

## 7. Samo za `dispatch`: sigurnost

- [ ] Kako se tretiraju bliski susreti, povlačenja i gubitak ekipe. Okruženje ih prijavljuje
      u `info`, ali nisu u nagradi. Native CA ih je naplaćivao (−0,1 i −1,0, red P-15 u
      [matrici pariteta](CA_CONTROL_PARITY.md)). Opcije su kazna u nagradi ili samo prijava,
      ili uslov neinferiornosti kao u ADR-030 §5.

## 8. Šta ostaje zatvoreno

- VALIDATION i TEST 2024 se ne otvaraju.
- Stvarni FEDS TRAIN početci su TASK-052, s vlastitom preregistracijom i usklađivanjem iz
  ADR-065 (jedan faktor vjetra, isti CRN seed, isti raster).
