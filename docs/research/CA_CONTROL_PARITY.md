---
type: Specification
title: "TASK-048 faza A — paritet native CA kontrole i common-control bridgea"
description: "Matrica razlika između native CA okruženja s jedinicama i zajedničkog B=1 bridgea, provjerljivi uslovi pariteta i opcije za fazu B; bez promjene ponašanja."
status: draft
sources:
  - resource: /src/wildfire_rl/synthetic_env.py
  - resource: /src/wildfire_rl/synthetic_ca.py
  - resource: /src/wildfire_rl/synthetic_real_cases.py
  - resource: /src/wildfire_rl/ca_controlled.py
  - resource: /src/wildfire_rl/paired_simulators.py
  - resource: /src/wildfire_rl/common_control.py
  - resource: /src/wildfire_rl/control_factory.py
  - resource: /src/wildfire_rl/feds_simfire_env.py
  - resource: /src/wildfire_rl/feds_observation_v2.py
  - resource: /tests/test_ca_control_parity.py
---
# TASK-048 faza A: šta agent zaista kontroliše u dva CA okruženja

> **Nastavak:** faza B je izvedena; opcije su odlučene u ADR-065
> ([poređenje](CA_PHASE_B_COMPARISON.md)).

Stanje 2026-12-06. Grana `f/task-048-ca-parity-spec`, baza `codex/action-value-pilot`
(`5fa32e25`). Ovo je **specifikacija i karakterizacija**:
- nema treninga;
- nema izmjena dinamike, nagrade ni opažanja;
- nema novih brojki o učinku politika.

TEST 2024, VALIDATION i budući FEDS holdout ostaju zatvoreni.

## Zašto ovo prije bilo kakvog novog učenja

Projekat danas ima **dva različita CA zadatka** koji se u izvještajima lako pomiješaju:

1. **Native CA** (`SyntheticSuppressionEnv`, ADR-028, TASK-035/038). Ovo je stvarni zadatak
   raspoređivanja resursa:
   - 2–4 jedinice (ekipe, dozeri) stižu tokom prva 3 h;
   - kreću se i grade liniju ćeliju po ćeliju, svaki sat dobijaju novu naredbu;
   - povlače se pred vatrom;
   - nagrada je težinska (urbano ×50), uz sigurnosne kazne.
2. **Common-control bridge** (`CABridgeEnv` + `CommonControlEnv`, ADR-043/049 i TASK-040–046 na arhivi
   `codex/separate-clip-pilot` @ `c4062a84`; TASK-047/049 na ovoj grani).
   Ovo je SimFire akcija (jedna trenutna linija od oko 1,26 km u jednom od 8 sektora, B=1,
   4 odluke po 12 h) primijenjena na CA dinamiku. Svrha je pošteno uporediti SimFire i CA na
   *istom* zadatku.

Svi learning rezultati poslije 21. 11. (upareni PPO, centrirana nagrada, odvojeni clipping,
action-value selektor) su na **bridgeu**. Oni ništa ne govore o tome da li agent može naučiti
raspoređivanje jedinica u native CA, niti o adaptaciji budžetu. Budžet je u bridgeu uvijek 1
(`common_control.py:64`).

Glavno pitanje predmeta je prilagodba agenta različitim budžetima intervencija. Zato prije
novog treninga treba tačno znati:
- po čemu se ta dva zadatka razlikuju;
- šta od toga je namjerno, a šta slučajno;
- koje uslove novi eksperiment mora zadovoljiti.

## Kako čitati matricu

- **Činjenica:** pročitano iz koda na baznom commitu i, gdje piše `test`, potvrđeno u
  [`tests/test_ca_control_parity.py`](../../tests/test_ca_control_parity.py).
- **Posljedica:** šta razlika znači za učenje ili poređenje. To je *pretpostavka* autora
  ove specifikacije, ne izmjereni efekat.
- **Uslov P-xx:** prijedlog provjerljivog uslova za fazu B. Nije odluka; odluka ide u ADR-063.

## Matrica razlika

| P | Dimenzija | Native CA | Bridge | Izvor | Posljedica |
|---|---|---|---|---|---|
| P-01 | Ritam odluka | odluka svakih **60 min**, 30 podkoraka od 2 min | odluka svakih **12 h**, 12 × 30 podkoraka; dinamika je ista CA | `synthetic_env.py:38-39`, `paired_simulators.py:54-57` · test | Native agent reaguje na promjenu vjetra unutar sata; bridge agent jednom u 12 h. Isti požar daje 12× više odluka u nativeu. |
| P-02 | Horizont i rep | `horizon` odluka (stvarni slučajevi: 48) + **12 h repa** bez jedinica, u oba rollouta | tačno 4 odluke / 48 h, **bez repa** | `synthetic_env.py:40, 593-601`, `synthetic_real_cases.py:37`, `paired_simulators.py:58` · test | Native ne nagrađuje samo odgađanje vatre; bridge ne vidi efekat linije poslije 48 h (isti problem kao SimFire, pregled 2026-11-11). |
| P-03 | Kraj epizode | završava čim se vatra ugasi; preostala no-op šteta se odmah pripisuje | uvijek 4 odluke; kad se vatra ugasi, simulacija samo stoji | `synthetic_env.py:589-592`, `paired_simulators.py:55` · test | Dužina epizode u nativeu zavisi od ishoda, u bridgeu ne. Za PPO to mijenja broj koraka po epizodi i vrijednosnu funkciju. |
| P-04 | Prostor akcija | `MultiDiscrete([17]*4)`: po jedinici stani, kreni ili gradi u 8 smjerova | `Discrete(9)`: no-op ili linija u sektoru | `synthetic_env.py:42, 253`, `common_control.py:51` · test | Potpuno različiti problemi učenja: kombinatorna kontrola više jedinica naspram izbora jednog od 9 smjerova. |
| P-05 | Šta je „budžet“ | **roster** jedinica (broj, vrsta, vrijeme dolaska); nema brojača linija; ograničenje je vrijeme × brzina gradnje | **broj linija** B; bridge prihvata samo B=1 | `synthetic_env.py:217-221, 384-400`, `synthetic_real_cases.py:44-45`, `paired_simulators.py:39`, `common_control.py:64` · test | Brojevi nisu zamjenjivi: „B=1“ nije isto što i „1 ekipa“. Adaptacija budžetu u nativeu znači promjenu rostera, u bridgeu promjenu broja linija. |
| P-06 | Proizvodnja linije | gradnja po NWCG brzinama; ekipa od 20 ljudi u gorivu 8 treba ~107 min po ćeliji od 180 m | linija od 7 ćelija (5+4 dijagonalno) pojavi se **odmah**, 2 ćelije ispred vodeće ivice fronta | `synthetic_env.py:84-99, 514-523`, `feds_simfire_env.py:53, 157-183` · test | Jedna bridge linija odgovara ~12,5 h rada jedne ekipe u gorivu 8, ali bez putovanja i rizika. Bridge je optimističniji. |
| P-07 | No-op i legalnost | no-op („stani“) je uvijek legalan po jedinici; gradnja je legalna samo na gorivoj, negorućoj ćeliji | no-op je uvijek legalan; sektor je legalan ako ima bar jednu ćeliju za liniju; v2 maska traži bar jednu gorivu ćeliju | `synthetic_env.py:372-394`, `feds_simfire_env.py:197-212`, `feds_observation_v2.py:27-34` · test | Ista riječ „no-op“ znači jednu stvar po jedinici i drugu po cijeloj odluci. Bridge može postaviti dio linije na negorive ćelije. |
| P-08 | Vrijeme u opažanju | **trenutno** vrijeme koje pokreće simulaciju u tom satu („perfect-current-forcing“) | **prethodni** gridMET zapis (lagged, kao ADR-030 za SimFire) | `ca_controlled.py:49, 56`, `control_factory.py:22`, `feds_simfire_env.py:374` · test | Native agent ima savršenu informaciju koju bridge i SimFire agent nemaju. To je bilo otvoreno pitanje od 10. 11. (HANDOFF_STAGE_1_2 §8). |
| P-09 | Sadržaj opažanja | `native` 21×N×N kanala, stanje jedinica (`unit_state`), forcing | terrain536 vektor iz 4×16×16 + 20×64×64 + izreza po sektoru | `ca_controlled.py:23-35`, `control_features.py`, `common_control.py:40-45` · test | Modeli i encoderi nisu prenosivi između okruženja. |
| P-10 | Mapa | stvarni slučajevi: izrez **128×128** oko početne maske | cijela **256×256** pločica | `synthetic_real_cases.py:36, 172-175`, `paired_simulators.py:15-16` · test | Isti požar ima drugi prostor širenja i drugi rizik dodira s rubom. |
| P-11 | Urbano (gorivo 91) | gori, šteta ×50 | pretvoreno u negorivo (99): ne gori i ne broji se | `synthetic_ca.py:47, 372-375`, `synthetic_real_cases.py:40`, `paired_simulators.py:17-19` · test | **Bitno za prioritetna područja (TASK-007):** bridge trenutno ne može mjeriti zaštitu urbanih ćelija. |
| P-12 | Faktor vjetra | stvarni slučajevi: **0,3** | **0,1** (isto kao zamrznuti SimFire WAF) | `synthetic_real_cases.py:39`, `control_factory.py:19-20` | Na istom požaru i istim gridMET vrijednostima CA širi vatru jače u nativeu. |
| P-13 | Seed širenja | `stable_case_seed(sid)` = sha256(id) | `spread_seed('TASK040:'+id+':'+replika)` | `synthetic_real_cases.py:55-58`, `control_factory.py:12-14` · test | Isti požar u dva okruženja ima različite slučajne brojeve; native i bridge nisu upareni po CRN-u. |
| P-14 | Nagrada | (no-op šteta − šteta agenta) / max(no-op ukupno, 20), **težinski** (urbano ×50); povrat = spašeni udio | −(prirast naplaćenih ćelija)/100 − 0,01 za nevažeću akciju; **bez težina** | `synthetic_env.py:331, 583-604`, `common_control.py:89` · test | Skale i ciljevi se razlikuju: udio spašene težinske štete naspram apsolutnog broja ćelija. |
| P-15 | Sigurnost | automatsko povlačenje (2 ćelije), bliski susret −0,1, gubitak jedinice −1,0 | ne postoji | `synthetic_env.py:44-47, 430-489, 604` · test | Native agent plaća rizik, bridge ne. Sigurnost se mora prijavljivati odvojeno (ADR-030 §5). |
| P-16 | Naplata linije | ćelija linije u no-op otisku je šteta (težinski) | ista ideja preko `score_line_damage` (netežinski) | `synthetic_env.py:333-336, 558-566`, `line_damage.py`, `common_control.py:16-37` · test | Pravilo je usklađeno po smislu, ali ne po težini (vidi P-11, P-14). |
| P-17 | Probojnost linije | u CA linija nikad ne gori; dijagonalni prolaz između dvije susjedne ćelije linije je blokiran | ista CA dinamika | `synthetic_ca.py:288-299` | Ovdje nema razlike između nativea i bridgea. Razlika je prema **SimFire-u**, gdje linija drži samo do ~980 ft/min (TASK-023). |

Redovi P-12 i P-17 nemaju zaseban test: P-12 traži stvarne FEDS ulaze, a P-17 nije razlika
između ova dva okruženja.

## Šta je namjerno, a šta nije

Ova procjena je pretpostavka, ne odluka:

- **Namjerno (svrha bridgea):** P-01, P-04, P-05, P-06 i P-09. Bridge je napravljen baš da
  CA dobije SimFire akciju (ADR-043, arhiva `c4062a84`).
- **Vjerovatno nenamjerno ili nedokumentovano kao izbor:**
  - P-11 (urbano nestaje u bridgeu);
  - P-12 (dva faktora vjetra za isti stvarni požar);
  - P-13 (različiti seedovi);
  - P-10 (128 naspram 256).

  Zbog njih „CA na stvarnom požaru“ u native i bridge izvještajima nije ista simulacija.
- **Svjesno otvoreno:** P-08 (current naspram lagged forcinga) i P-02/P-03 (rep i kraj
  epizode).

## Predloženi uslovi pariteta za fazu B

Svaki uslov treba test **prije** promjene koda (AGENTS.md):

1. **P-11:** Jedno pravilo za gorivo 91 u oba CA puta. Ili urbano gori i ima težinu u oba,
   ili je negorivo u oba. Bez toga TASK-007 nije izvodljiv na bridgeu.
2. **P-12, P-13, P-10:** Ista simulacija za isti stvarni požar: isti faktor vjetra, isti
   izrez i isti CRN seed (ili eksplicitna tablica mapiranja), da se native i bridge ishodi
   mogu upariti.
3. **P-08:** Jedan zapisan vremenski ugovor za svaku politiku u istom poređenju (lagged ili
   current), uz oznaku u `info`. Miješanje je zabranjeno.
4. **P-02, P-03:** Ista pravila horizonta, repa i kraja epizode unutar jednog poređenja. Rep
   se prijavljuje odvojeno.
5. **P-05, P-06:** Ako se poredi budžet, unaprijed zadana konverzija (npr. 1 linija = 1
   smjena ekipe od 12 h u zadanom gorivu) ili odvojeni budžetski nivoi po okruženju, bez
   tvrdnje o numeričkoj zamjenjivosti.
6. **P-14, P-15:** Primarna metrika ista za sve politike u poređenju (npr. netežinske
   spašene ćelije s naplatom linije). Težinska i sigurnosna metrika se prijavljuju odvojeno
   kao uslov neinferiornosti.

## Opcije za fazu B (odluka tima u ADR-063)

| Opcija | Šta znači | Prednost | Cijena i rizik |
|---|---|---|---|
| **(a) Budžetski režim u native CA** | native dobija B-linija režim: B ∈ {0,1,2,4} smjena, odluka na 12 h, jedinice i dalje putuju i grade | adaptacija budžetu postaje mjerljiva na realističnijoj intervenciji; najbliže pitanju predmeta | nova implementacija i testovi; novi namespace epizoda; učenje teže (više koraka) |
| **(b) Bridge s gradnjom kroz vrijeme** | bridge zadržava Discrete(9), ali linija se gradi postepeno brzinom jedne ekipe | mala promjena, ostaje uporedivo sa SimFire-om | i dalje bez kretanja, jedinica i sigurnosti; SimFire paritet se gubi |
| **(c) Bez spajanja, samo usklađivanje P-10–P-13** | uskladiti urbano, vjetar, izrez i seed; zadatke prijavljivati odvojeno | najjeftinije; čisti nenamjerne razlike | ne odgovara direktno na adaptaciju budžetu |

**Preporuka autora:** prvo (c), jer je to mali PR i preduslov za svako poređenje, a zatim
(a), uz preregistraciju budžeta i scenarija prije bilo kakvog treninga. Opcija (b)
vjerovatno ne vrijedi truda, jer su SimFire B=1 rezultati već iscrpno istraženi (ADR-034, arhiva `c4062a84`).

## Provjera

```sh
PYTHONPATH=src python -m unittest tests.test_ca_control_parity -v
python scripts/run_ci_tests.py --expected-skips tests/ci_expected_skips.txt
```

Testovi ne trebaju SimFire, `torch` ni lokalne `.local/` podatke. Rade na sintetičkim
fixtureima 32×32 (native) i 256×256 (bridge). Svaki test u imenu klase navodi P-redove koje
pokriva.

## Granice

- Ništa ovdje ne mjeri da li je native ili bridge „bolji“ za učenje.
- Ništa ne mijenja ranije brojke (ADR-034–057 na arhivi `c4062a84`, ADR-058 na `main`-u,
  ADR-059–062 u PR-u #23).
- CA nije fizički validiran simulator; paritet okruženja nije fizička validacija.
