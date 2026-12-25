---
type: Project Context
title: Projektni kontekst i stanje istraživanja
description: Sažetak posljednjih CA/SimFire nalaza, njihovih ograničenja i predloženog nastavka.
status: stable
generated: {by: "process:codex", at: "2026-12-01T14:36:13Z"}
sources:
  - resource: /docs/STATUS.md
  - resource: /docs/NEXT_SESSION.md
  - resource: /docs/specs/DECISION_RECORDS.md
  - resource: /reports/real-fire-data/feds-simfire-train-noop-screen-v1.json
  - resource: /reports/real-fire-data/feds-simfire-policy-benchmark-v1.json
---
# Projektni kontekst

## Najnovije — 2026-12-17, ADR-083–085: stvarni požari i završni izvještaj

- Svih šest faza iz ADR-078 je završeno. H1 nije potvrđena. Nijedan od četiri primarna
  testa na T2 nije pokazao prednost hibrida A ili dotreninga B prema zadanim kriterijima.
- Na T3 je H2 podržana za P u poređenju s K. Gubitak sintetičke zone manji je za oko
  4 pp na oba budžeta. Pravilo `toward_zone` izgubilo je oko 12 pp manje zone od P.
- U simulatoru s ulazima iz FEDS-a hibrid A prošao je razvojnu provjeru na TRAIN-u.
  VALIDATION 2023 i TEST 2024 pokazali su neinferiornost prema `downwind` u granici 2 pp
  na B=2. Na TEST-u razlika iznosi +0,40 pp (95% interval od −0,11 do +0,98 pp).
  Prednost nije potvrđena.
- Završni izvještaj: [FINAL_REPORT](../docs/research/FINAL_REPORT.md); posteri koriste jednostavne nazive („RL agent“, „hibrid“, „pravilo niz vjetar“), a tabela pojmova u izvještaju ih veže za interne (v3, hibrid A, `downwind`).

## Najnovije — 2026-12-13, ADR-079/080: hibrid A i dotrening B na T2 (TASK-057)

- **Plan prije podataka (ADR-079):** test skup T2 od 187 požara (seedovi 76000–76325, 328
  slučajeva); primarno A i B − `downwind` na B=2 i B=4, Holm preko 4, prosjek kao mjera.
- **Rezultat (ADR-080):** nijedan test ne prolazi. A +0,89 / +0,60 pp, B +0,64 / +0,19 pp.
  - Opisno su A i B bolji na 57–63% požara; sigurnost je jednaka.
  - B − A je negativno: dotrening ne pomaže.
- **Tumačenje:** prepuštanje prve odluke pravilu pretvara −1,65 pp (ADR-077) u mali plus; više
  treninga ne pomaže. Rezultat važi za simulator s buldožerima.

## Ranije — 2026-12-12, ADR-078: plan dalje po fazama

- Faze 1 → 2a (hibrid A) → 2b (dotrening B) → 3 sinteza → 4 stvarni TRAIN → 5 VALIDATION → 6
  TEST 2024, svaka s uslovom prelaska ([plan](../docs/research/ROADMAP_AFTER_TASK051.md)).
- Novi sintetički test skupovi imaju 187 požara.
- Historija: [TASK_051_HISTORY](../docs/research/TASK_051_HISTORY.md).

## Najnovije — 2026-12-12, ADR-077: TASK-051 završen

Od 65 početnih požara u test je ušlo 56 (95 slučajeva). U postavci S2 s buldožerima
(učenik K1e, 60.000 odluka) nijedan primarni test nije prošao prag.
- C1: osnova −1,65 pp prema `downwind` na B=2, CI [−4,8; +1,2], bolja na 31 od 56 požara.
- C2: fine-tuning po B nije pokazan (najbliže B=4 prema kontroli, +0,95 pp, Holm 0,37);
- C3: sigurnost neinferiorna.

Prednost iz provjere učenja (trening požari) se nije prenijela na nove požare. Nalaz važi za
simulator.

## Najnovije — 2026-12-10, ADR-073–076: dijagnoza, buldožeri, agent nadmašuje `downwind`

- **Zamrznute postavke ne uče:** provjera v1 FAIL, a podešavanje NONE.
- **[Dijagnoza](../docs/research/TASK_051_DIAGNOSIS.md):** ručne ekipe grade ~4 ćelije linije, a
  ishod određuje neopaženi seed širenja.
- **Provjera signala (ADR-074):** buldožeri daju uticaj, a druga odluka u 12 h je naučiva.
- **v2 (ADR-075):** agent na nivou `downwind`.
- **v3 (ADR-076, K1e, 60.000 odluka):** PASS 3 od 3, +1,6 do +1,8 pp iznad `downwind` na trening
  požarima.
- **Sljedeće:** puni run v3 (C1/C2 na eval požarima); u toku.

## 2026-12-08, ADR-072: plan TASK-051 zamrznut

[Plan TASK-051](../docs/research/TASK_051_PLAN.md) je zamrznut poslije timing pilota
(`configs/frozen/task-051-budget-learning-v1.json`): 10 MaskablePPO agenata na `dispatch`,
osnova na B=2, fine-tune na B=1 i B=4, kontrola, 6 primarnih testova uz Holm, sigurnost kao
uslov. Procjena je ~35 h na 3 radnika. Trening nije pokrenut.

## 2026-12-07, ADR-070: `dispatch` je platforma

Tim je izabrao `DispatchLineEnv`; `timed` je mjerno jači, ali `dispatch` reaguje na budžet i
realniji je ([sva mjerenja](../docs/research/PLATFORM_CHOICE.md)). PR-ovi #23–#25, #29 i #28 su
u `main`-u, a #26 je otvoren kao rezerva. [Plan TASK-051](../docs/research/TASK_051_PLAN.md)
(ADR-071) je tada bio predložen. Postojeći dokazi CA naspram SimFire-a i plan
poštenog mjerenja: [TASK-056](../docs/research/CA_VS_SIMFIRE_EVIDENCE.md).

## 2026-12-07, review PR-ova #24–#29

Obje alternative za TASK-050 su u ugovoru v2 (74 vrijednosti opažanja, s historijom linija po
sektoru), s filterom malih požara i testovima spremnosti za trening; tim spaja jednu. Ispravke
činjenica su dopune ADR-065 (izbor na granici, headroom na istom seedu, radno vrijeme `timed`
ekipe) i ADR-068 (medijan rasta 1.366, prag samo na originalnom seedu). Šta preregistracija
TASK-051 mora fiksirati: [checklista](../docs/research/TASK_051_PREREG_CHECKLIST.md).

## 2026-12-06, TASK-054 (ADR-069, alternativa B za TASK-050)

[`DispatchLineEnv`](../docs/research/DISPATCH_CONTROL_ENV.md): prava native ekipa koja putuje, gradi i povlači se; mijenja izbor iz ADR-065 i traži novi ADR prije TASK-051. Reproducira zamrznuti runner
bit-identično. Tim spaja ovaj PR (#28) ili PR #26, ne oba.

## 2026-12-06, TASK-053 (ADR-067/068)

[Provjera budžeta](../docs/research/BUDGET_RESPONSE_CHECK.md): na 36 većih sintetičkih požara
najbolji plan s 4 smjene spasi više od plana s 1 i na drugom seedu širenja (+12,4 pp
[+5,8; +20,0], medijan +1,0 pp). Po pravilu `timed` reaguje, a `dispatch` na istim požarima
opisno daje +6,6 pp. Okruženje za učenje postoji u dvije alternative (#26 `timed`, #28
`dispatch`); tim spaja jednu po planu u [HANDOFF](../HANDOFF.md). TASK-051 zatim koristi veće
požare i ocjenu na drugim seedovima.

## 2026-12-06, TASK-048 faza B (ADR-065)

[Sve tri opcije su isprobane](../docs/research/CA_PHASE_B_COMPARISON.md) na 59 sintetičkih
požara, uz pravilo zamrznuto prije ishoda. Studiju budžeta nosi `timed`: linija se gradi
brzinom jedne ekipe tokom smjene od 12 h. Obavezni su jedan faktor vjetra, isti CRN seed i
isti raster. `dispatch` je tijesno drugi, a `instant` je optimistična referenca. Budžet slabo
djeluje na malim požarima. Sljedeće je TASK-050; definicija završetka je u
[NEXT_SESSION](../docs/NEXT_SESSION.md).

## 2026-12-06, TASK-048 faza A (ADR-063)

[Paritet native CA i bridgea](../docs/research/CA_CONTROL_PARITY.md) je zapisan kao 17 redova
razlika s testovima. Native CA i common-control bridge nisu isti zadatak: razlikuju se po
budžetu (roster jedinica naspram broja linija), ritmu odluka, urbanom gorivu, vjetru,
izrezu, seedu i vremenu u opažanju. Bez promjene ponašanja i bez treninga; tim bira fazu B.

## Trenutno stanje — 2026-12-01, ADR-062

[TASK-049](../docs/research/ACTION_VALUE_ROBUSTNESS.md) je zadnja završena provjera.
Frozen CA model daje 10,76% prema 8,70% najjače reference preko tri širenja, ali
rezultat nije stabilan: u jednoj replici je 5,24% prema 12,43%. LOO na 61 TRAIN
slučaju daje CA 14,15% prema 11,09%, a SimFire 2,21% prema 7,30%. Near/better
kriteriji nisu prošli. To je razvojna usporedba na ranije korištenim slučajevima,
ne nezavisni holdout, fizička validacija ili potvrda RL/budžetske prednosti.

Nema aktivnog runa. Rezultat je na pushanoj grani `codex/action-value-pilot`
(`5fa32e25`, PR #23). U to vrijeme PR #22 nije bio spojen; spojen je 2026-12-06. TASK-048
je kasnije urađen (ADR-063–065).
TEST 2024 i stvarni VALIDATION ostaju zatvoreni.

**Ranija integracijska osnova — ADR-058:** [sažeta jezgra](../docs/research/CA_CORE_INTEGRATION.md)
zadržava runtime i testove; njena istorija je odvojena od action-value istraživanja.
CA observation/native-unit parity nije riješena samim postojanjem te jezgre.


MPVI projekat istražuje prilagodbu RL agenta različitim budžetima intervencija pri
šumskim požarima, uz poređenje sa zamrznutim modelom i heuristikama. Zahtjevi predmeta
su sažeti u [rubrici](../docs/research/REQUIREMENTS_AND_RUBRIC.md). Aktivni benchmark
koristi SimFire, FPA-FOD početne uslove i FEDS-CONUS vremenske obode; stariji
CFSDS/Cell2Fire rad ostaje odvojen i historijski.

## Istraživački pravac

Korisnik je odabrao **SimFire + FPA-FOD + FEDS-CONUS**, uz FLE/ICS-209 samo kao
ograničeni post-hoc kontekst. Split je po godini: train 2018/2019 (98 aktivnih slučajeva),
validation 2023 (20), test 2024 (zatvoren). Okvir obuhvata veće požare u deset zapadnih
država i nije reprezentativan za sve požare. FEDS/FPA veza ostaje provisionalna. CA je
drugi eksperimentalni backend, a u posljednjim action-value nalazima korišten je B1
common-control bridge; nije zamijenio SimFire kao fizički potvrđen model.

## Historija SimFire/FEDS ponovnog pokretanja — ADR-029, 2026-11-09

- **Greška.** gridMET uzorkovanje je svim požarima jedne godine davalo vrijeme prvog
  požara te godine (97/99 TRAIN, 19/20 VALIDATION). Ispravljeno u PR #3.
- **Posljedica.** SimFire gate, validacija, benchmark, studija budžeta i test CA politika
  na stvarnim požarima (ADR-022–028) nisu važeći zaključci; sekcije ispod su historija.
- **Druge potvrđene greške.** IoU uključuje početnu površinu; dijagonalne linije
  propuštaju vatru; PPO nije bolji od nasumične linije; u CA se napredak linije briše pri
  promjeni smjera, a ćelije linije se računaju kao spašene.
- **Ispravke.** TASK-021–027 su spojeni; odluke su u ADR-029 i ADR-030.
- **Faza 1 (ADR-031, 2026-11-09).** Gate po IoU rasta je prošao na 98 TRAIN požara; zamrznut
  je WAF 0.10 / ROS 1.0 (0.0958 prema 0.0258 za elipsu), VALIDATION ocijenjen jednom (0.0983
  prema 0.0278). Oba IoU su ispod 0.10 i simulator prerasta nerastuće požare, pa PASS nije
  fizička validacija.
- **Faza 2 (ADR-032, 2026-11-10).** Benchmark s 10 seedova na tom zapisu: nijedan od šest
  primarnih testova ne odbacuje nultu hipotezu; osnovni PPO se ne razlikuje od nasumične legalne
  linije ni od najbolje TRAIN heuristike, a fine-tuning po budžetu ne daje mjerljiv dobitak.
  Većina politika nauči jedan fiksan smjer. Simulatorski rezultat, ne dokaz o gašenju. Faza 3
  čeka korisnikovu odluku; redoslijed je u [NEXT_SESSION](../docs/NEXT_SESSION.md).

- **Pregled 2026-11-11 (historijski).** Literatura i dijagnoza nakon faze 2, bez treninga: rezultat je
  očekivan; kratke epizode vjerovatno nisu uzrok; ključno je da li se najbolja linija može
  predvidjeti iz opservacije. Tadašnji plan TASK-028–033 i odluke:
  [sažetak](../docs/research/review-2026-11-11/SUMMARY.md).

## Ranije — sintetički CA trening (ADR-028), 2026-11-05

- **Trening.** Agent se trenira samo na proceduralno generisanim sintetičkim požarima,
  u vlastitom CA simulatoru ([spec](../docs/research/SYNTHETIC_CA_ENV.md)):
  - vjerovatnoća paljenja zavisi od tipa goriva;
  - jedinice imaju fizičke brzine kretanja i gradnje linije;
  - nagrada je kontrafaktualna, protiv no-op rollouta;
  - jedinice se povlače po LCES pravilu i kažnjavaju se bliski susreti i gubici.
- **Uloga stvarnih slučajeva.** 119 FEDS startova služi samo kao jednokratni test
  zaključanih politika. Ishod je simuliran.
- **Rezultat.**
  - PPO od nule nije dostigao heuristiku.
  - `policy-v1` (imitacija direct_flank, pa PPO) je na sintetičkoj validaciji izjednačena
    s direct_flank (preregistrovani kriterij: FAIL) i jasno bolja od no-op.
  - Na stvarnim startovima čuva u prosjeku 12% no-op štete po slučaju više od no-op, uz
    upola manje bliskih susreta od direct_flank.
- **Granica.** Jaz kalibracije prema FEDS-u je velik (medijan IoU 0.27–0.30 na 48h).
  Detalji su u ADR-028 i [izvještajima](../reports/synthetic/index.md).
- **Odnos prema ranijem radu.** Koraci 5–8 ispod su historijski i ostaju na snazi kao
  dokaz da SimFire gate pada.

## Stanje koraka 5–8 — 2026-11-04

- **Kalibracija (korak 5) je FAIL.** Nakon dijagnoze i preregistrovane 3×3 mreže
  (ADR-023/024) nijedan zajednički SimFire parametar ne pobjeđuje persistence i elipsu
  istovremeno na TRAIN-u. Deficit dolazi iz požara koji u FEDS-u ne rastu, vjerovatno
  zaustavljenih ili ugašenih; slobodno-goreći no-op to ne može predstaviti. Zamrznuti
  gate zapis je `FAIL_exploratory` i gotovo ne širi vatru.
- **Validation (korak 6)** je skoriran jednom po zapisu
  ([izvještaj](../reports/real-fire-data/feds-simfire-validation-noop-v1.json)).
- **Koraci 7–8** rade na zasebnom, jasno označenom free-burn stress zapisu (ADR-024–027):
  jedinica budžeta je smjena ekipe od 20 ljudi = linija od ~1.26 km. Osnovni PPO pobjeđuje
  no-op, fine-tuning po budžetu nema mjerljive koristi, a downwind heuristika je jednako
  dobra ili bolja ([sažetak](../reports/real-fire-data/feds-simfire-policy-benchmark-v1.json)).

## Šta je potvrđeno, a šta nije

- Ulazi i no-op rezultati su reproducibilni na drugom računaru (isti hashovi, isti IoU).
- Benchmark je determinističan; politike dobijaju iste scenarije, budžete, opservacije i seed.
- Nije potvrđena fizička kalibracija SimFire-a, korist RL-a u stvarnom gašenju, niti
  korist prilagodbe budžetu. FEDS su satelitske procjene, gridMET je grubi proxy.
- Prioritetna područja (TASK-007), gradnja linije kroz vrijeme i TEST evaluacija nisu rađeni.
  *2026-12-15:* TASK-007 je urađen (ADR-081/082): H2 je podržana u simulatoru (gubitak sintetičke
  zone ~4 pp manji, bez mjerljive cijene), a pravilo `toward_zone` čuva zonu još više
  ([preostali posao](../docs/research/PROJECT_REMAINING_WORK.md)).
  *2026-12-15:* završna faza pripremljena (docs/research/FINAL_PHASE_PLAN.md, ADR-083 prijedlog);
  ništa nije pokrenuto, odluke D1–D7 prije koda.

## Šta prvo raditi

Aktuelni prijedlog i granice su u [NEXT_SESSION](../docs/NEXT_SESSION.md) i
[BACKLOG](../docs/BACKLOG.md). Stari TASK-028–033 prijedlozi ispod potiču iz
pregleda 2026-11-11 i historijski su; ne određuju naredni posao nakon ADR-062.

1. Timski odlučiti o growth-aware gateu ili modelu zaustavljanja prije tvrdnje o
   kalibraciji, i o tome da li stress scenarij ostaje radni simulator.
2. Ako se nastavlja korak 8: nova preregistracija s jačim signalom budžeta (više linija po
   odluci ili duži vijek aktivne ćelije) i više seedova.
3. TASK-007 i TASK-009 (poster); TEST 2024 tek na kraju, sa zaključanim politikama.

TASK-012 CFSDS izbor i Firehose TASK-004c su historijski, odvojeni pravci. Kasnija
odluka/ADR ima prednost nad starijim task opisima.

## Kako nastaviti

1. Pročitati [STATUS](../docs/STATUS.md), [NEXT_SESSION](../docs/NEXT_SESSION.md) i
   najnoviji unos u [odlukama](../docs/specs/DECISION_RECORDS.md).
2. Koristiti [HANDOFF](../HANDOFF.md) za novi klon i
   [mapu koda](code-map.md) za relevantne fajlove.
3. Nakon bitnog pomaka osvježiti izvore i navigaciju prema
   [pravilima održavanja](maintenance.md).

Ovaj sažetak je ulaz za ljude i agente; detaljni izvještaji/odluke su kanonski.
Ako su u sukobu, najnovija korisnička odluka i najnoviji ADR imaju prednost; ažurirati
sažetak i zabilježiti neslaganje.
