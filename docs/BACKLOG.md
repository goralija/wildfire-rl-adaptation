---
type: Backlog
title: Naredni zadaci
---
# Naredni zadaci

## 2026-12-15 (kasnije) — završna faza (faze 4–6)

| ID | Stanje | Sljedeće |
| --- | --- | --- |
| TASK-052 (faza 4) | **završeno** (ADR-083 dopune): kapija D6 prolazi; A − `downwind` B=2 +0,07 pp, sigurnost jednaka | — |
| TASK-052 (faza 6, TEST 2024) | **završeno** (ADR-085 dopune): `not_worse`, A − `downwind` B=2 +0,40 pp [−0,11; +0,98], 19 požara | — |
| TASK-009 (izvještaj i poster) | **završeno**: [FINAL_REPORT](research/FINAL_REPORT.md), `reports/figures/final-poster.html` | merge PR #36 (Harun) |
| TASK-052 (faza 5, VALIDATION) | **završeno** (ADR-084 dopune): presuda `not_worse`, A − `downwind` B=2 −0,16 pp [−0,67; +0,14], 7 požara | ADR-085: TEST 2024 |
| VALIDATION (faza 5) | čeka kapiju D6 | ADR-084, preuzimanje 20 požara, jedno pokretanje |
| TEST 2024 (faza 6) | **završeno** (ADR-085 dopune): presuda `not_worse`, A − `downwind` B=2 +0,40 pp [−0,11; +0,98], 19 požara, 10/4/5 | završni izvještaj, poster, merge (Harun) |
| Završetak | čeka | izvještaj, poster, Google dokument, merge, backup `.local` |

## 2026-12-15 — TASK-007 završen; sljedeća je faza 4

| ID | Stanje | Sljedeće |
| --- | --- | --- |
| TASK-007 | **završeno** (ADR-081 plan, ADR-082 rezultat, PR #35): H2 podržana na B=2 i B=4 (−4 pp gubitka zone, bez mjerljive cijene); `toward_zone` čuva zonu ~12 pp više | merge PR #35 (Harun) |
| TASK-052 (faza 4) | sljedeće, poslije TASK-007 | razlog tima u ADR, adapter |

## 2026-12-14 — lanac #30 → #34 spojen; otvorene su dvije odluke tima

| ID | Stanje | Sljedeće / zavisi od |
| --- | --- | --- |
| TASK-052 (faza 4) | čeka odluku tima s razlogom (prag ADR-079 nije prođen) | adapter FEDS → `LineCase`; bez treninga na stvarnim podacima |
| TASK-007 | čeka odluku tima | RQ-002 / H2; nezavisno od faze 4; opcije u [preostalom poslu](research/PROJECT_REMAINING_WORK.md) |
| Google dokument | čeka | uskladiti sa završnim stanjem poslije obje odluke |
| `.local` backup | preporučeno | v3 i B modeli, `sample-train.pkl`, T2 pkl i `jobs/*.json` su samo na disku C: |

## 2026-12-12 (kasnije) — plan po fazama (ADR-078)

| Faza | ID | Stanje | Uslov prelaska |
| --- | --- | --- | --- |
| 0 | dokumentacija | završeno ([historija](research/TASK_051_HISTORY.md), [plan](research/ROADMAP_AFTER_TASK051.md)) | — |
| 1 | TASK-057 prereg | završeno: ADR-079, kod, T2 (187 požara, 328 slučajeva) | ispunjen |
| 2a | TASK-057 A | završeno: +0,89 pp (B=2), +0,60 pp (B=4), prag nije prođen; opisno bolji na 108/117 od 187 požara | ispunjen (rezultat zapisan) |
| 2b | TASK-057 B | završeno (ADR-080): B +0,64 / +0,19 pp, prag nije prođen; B − A negativno | ispunjen (rezultat zapisan) |
| 3 | TASK-009 | završeno: izvještaj, 6 grafikona, poster | izvještaj napisan ✓; razlog za stvarne podatke: **odluka tima** (prag nije prođen) |
| 4 | TASK-052 | čeka fazu 3 | politika opravdava trošenje VALIDATION skupa |
| 5 | VALIDATION | čeka fazu 4 | jednom, po planu |
| 6 | TEST 2024 | na kraju projekta | jednom |
| — | TASK-056 | predloženo, nezavisno | odluka tima |
| — | TASK-007 | čeka odluku tima; nije u fazama ADR-078 ([preostali posao](research/PROJECT_REMAINING_WORK.md)) | RQ-002 / H2: preregistrovani sintetički eksperiment na T3 ili ADR „nije adresirano“ |

## 2026-12-12 — TASK-051 završen (ADR-077)

| ID | Stanje | Sljedeće / zavisi od |
| --- | --- | --- |
| TASK-051 | završeno: C1, C2 i C2k nisu pokazani, C3 prolazi ([ADR-077](specs/DECISION_RECORDS.md), [dijagnoza](research/TASK_051_DIAGNOSIS.md)) | zatvaranje i merge (tim) |
| TASK-009 | sljedeće | sinteza, grafikoni i poster sa svim pokušajima ADR-072–077 |
| TASK-052 | upitno | stvarni FEDS početci; traži novo pitanje i odluku tima |
| TASK-056 | predloženo | CA naspram SimFire-a; nezavisno od TASK-051 |

## 2026-12-07 — `dispatch` izabran (ADR-070); plan TASK-051 predložen

| ID | Stanje | Sljedeće / zavisi od |
| --- | --- | --- |
| TASK-055 | završeno: izbor `dispatch`, PR-ovi #23–#25, #29 i #28 spojeni, #26 otvoren kao rezerva ([izbor](research/PLATFORM_CHOICE.md)) | — |
| TASK-051 | plan zamrznut (ADR-072); testovi, runner i timing pilot urađeni ([plan](research/TASK_051_PLAN.md)) | trening (~35 h, na korisnikov znak) → izvještaj → ADR s rezultatom |
| TASK-052 | predloženo, traži ADR | stvarni FEDS TRAIN početci na `dispatch`; javni ulazi (~2,3 GB), adapter FEDS → `LineCase`; poslije TASK-051 |
| TASK-056 | predloženo ([dokazi i plan](research/CA_VS_SIMFIRE_EVIDENCE.md)) | CA naspram SimFire-a (i SimFire s niskim WAF-om) na TRAIN; Python 3.9 i Build Tools za SimFire |
| faza 3 (ADR-030) | zatvorena ADR-070 | zamijenjena s TASK-051 |
| `dispatch` | platforma (ADR-070) | ranija oznaka „razvojni kandidat, nije platforma“ više ne važi |
| TASK-007 | čeka | jedno pravilo za gorivo 91 na platformi; poslije TASK-051 |
| TASK-009 | čeka | sinteza, grafikoni i poster; zavisi od TASK-051 (i TASK-052) |

## 2026-12-07 — review PR-ova #24–#29; obje platforme spremne

| ID | Stanje | Sljedeće / zavisi od |
| --- | --- | --- |
| TASK-050 / TASK-054 | otvoreni PR #26 (`timed-line-v2`) i #28 (`dispatch-line-v2`), spremni za review i trening | tim bira jedno; plan merganja u [HANDOFF](../HANDOFF.md); za `dispatch` novi ADR |
| TASK-051 | čeka izbor platforme; traži preregistraciju prije koda | [checklista](research/TASK_051_PREREG_CHECKLIST.md): okruženje, kontrola, učenik, novi seedovi i soli, prag rasta na svakom seedu, medijan, računanje |
| faza 3 (ADR-030) | formalno čeka odluku | tim odlučuje da li je TASK-051 zamjenjuje |

## 2026-12-06 — TASK-048 zatvoren (ADR-065); put do završetka

| ID | Stanje | Sljedeće / zavisi od |
| --- | --- | --- |
| TASK-048 faza B | završeno: sve tri opcije isprobane, izbor `timed`, usklađivanje P-10/12/13 obavezno ([rezultat](research/CA_PHASE_B_COMPARISON.md)) | — |
| TASK-050 | čeka izbor tima | Gym okruženje platforme s budžetom; dvije alternative: PR #26 `TimedLineEnv` (ADR-066) ili PR #28 `DispatchLineEnv` (TASK-054, ADR-069); spaja se tačno jedna, po [HANDOFF](../HANDOFF.md) |
| TASK-054 | otvoren PR #28 (alternativa B), čeka izbor tima | [`DispatchLineEnv`](research/DISPATCH_CONTROL_ENV.md) (ADR-069): ista vrsta akcija, budžeta, opažanja i nagrade, ali ekipa putuje, gradi i povlači se; samostalan modul |
| TASK-053 | završeno (ADR-067/068) | [provjera budžeta](research/BUDGET_RESPONSE_CHECK.md): R1 +12,4 pp [+5,8; +20,0] na 36 većih požara; `timed` ostaje; `dispatch` opisno +6,6 pp [+2,2; +12,2] |
| TASK-051 | čeka izbor platforme, traži ADR prije koda | sintetički pilot učenja i fine-tuninga po budžetu; uslovi iz ADR-068: no-op rast ≥ 500 ćelija, ocjena na drugim seedovima širenja; zavisi od TASK-050 (izbor #26 ili #28) i TASK-053 |
| TASK-052 | predloženo, traži ADR | ista platforma na FEDS TRAIN; zavisi od TASK-050 i ulaza s Harunovog računara |
| TASK-007 | odblokirano odlukom o P-11 | jedno pravilo za gorivo 91 na platformi, težinska metrika sekundarno; zavisi od TASK-050 |
| TASK-009 | čeka | sinteza, grafikoni i poster; zavisi od TASK-051 (i TASK-052) |
| dispatch | razvojni kandidat | nije platforma; moguća kasnija verzija s boljim vođom ekipe |

## 2026-12-06 — TASK-048 faza A završena (ADR-063, predloženo)

| ID | Stanje | Sljedeće |
| --- | --- | --- |
| TASK-048 faza A | završeno: [matrica P-01–P-17](research/CA_CONTROL_PARITY.md), 19 karakterizacijskih testova, bez promjene ponašanja | pregled i merge |
| TASK-048 faza B | čeka odluku tima u ADR-063: (a) budžet u native CA, (b) gradnja u bridgeu, (c) usklađivanje P-10–P-13 | test prije koda; preregistracija prije treninga |
| TASK-007 | blokirano P-11 | bridge ne broji urbano; prvo jedno pravilo za gorivo 91 |

## 2026-12-01 — TASK-049 završen, sljedeće je definirati CA kontrolu

[ADR-061/062](research/ACTION_VALUE_ROBUSTNESS.md): frozen CA model tri širenja i
LOO61 oba backenda. Pozitivan CA prosjek, ali spread1 slabiji i svi kriteriji false.
Bez aktivnog računanja, holdouta ili mergea. TASK-048 je prijedlog za izradu
native-control/budget parity specifikacije prije treninga. Očekivani izlaz:
matrica razlika između native CA i common-control bridgea (observation i vrijeme
forcinga, akcije/maske, budžet, trajanje intervencije, no-op, horizon, nagrada i
završna stanja) te mali broj provjerljivih parity uslova. To još nije odobren task
za implementaciju ili računanje. Vidi [NEXT_SESSION](NEXT_SESSION.md).

## 2026-11-28 — dopuna TASK047 prije mergea

[ADR-059/action-value pokušaj](research/ACTION_VALUE_PILOT.md) završio je dopunu integracijskog
TASK047 jednim ograničenim TRAIN45/16 eksperimentom na zasebnoj grani (ADR-060).
CA povoljan prosjek, frozen kriteriji false; audit PASS. Bez daljeg kandidata; TASK-048 CA control/native parity ugovor ostaje odvojeni prijedlog.

## 2026-11-24 — završetak ove faze

Završeni B1/optimizer rad do TASK046 je na sačuvanoj research grani. Odgođeni
TASK037/039 i native parity nisu proglašeni završenim. TASK047 izdvaja malu jezgru za
review/merge; [sažetak](research/CA_CORE_INTEGRATION.md). Nema novog optimizer testa.
Predloženi TASK-048 je zaseban CA control/native unit parity ugovor poslije integracije.
Starije otvorene liste ispod su historijske; aktuelan je ADR-058 i NEXT_SESSION.


## Historijski prioritet — 2026-11-12 (pregled nakon faze 2)

Plan i razlozi: [pregled 2026-11-11](research/review-2026-11-11/SUMMARY.md).

**Napomena 2026-12-06:** tabela ispod je stanje od 12. 11. TASK-028–030 su kasnije urađeni na
arhivskoj grani `codex/separate-clip-pilot` @ `c4062a84` (ADR-033–034, naplata linije i
offline B=1 provjera). Na `main` su sažeti kroz ADR-058; puni zapisi su na arhivi.

| ID | Stanje | Sljedeće |
| --- | --- | --- |
| TASK-028 | predloženo | ocjena s naplatom linije (ćelija linije koju bi no-op vatra spalila je šteta); test prije koda; kao zvanična metrika traži ADR |
| TASK-029 | predloženo, bez ADR-a (TRAIN, eksploratorno) | iscrpna B=1 tablica: 33 niza po požaru, ishod, opservacije, legalni sektori, ćelije linije, no-op otisak; pilot 20 požara = TRAIN benchmark, pa 98 |
| TASK-030 | predloženo, bez ADR-a (TRAIN, eksploratorno) | offline ocjena: fiksni sektor, podešeno pravilo, selektor, tabelarni RL, BC; LOO po požaru; prag ≥30 ha i ≥25% jaza |
| TASK-031 | opcionalno, ADR ako se usvoji | B=1 tablica s „repom“ od 48 h bez odluka |
| TASK-032 | ADR prije | planer sa zadnjim viđenim vremenom; „vidovita“ gornja granica odvojeno |
| TASK-033 | ADR prije | B=2/B=4, novo VALIDATION korištenje (B=1 glavni test), BC+PPO ili čisti RL |

## Aktivni prioritet — 2026-11-09 (ADR-029, ispravke prije ponovnog pokretanja)

Rezultati ADR-022–028 su nevažeći zbog gridMET greške; redoslijed i prihvat su u
[NEXT_SESSION](NEXT_SESSION.md).

| ID | Stanje | Sljedeće |
| --- | --- | --- |
| TASK-021 | završeno (PR #8) | CI posao `numeric` s tačnim spiskom preskočenih testova |
| TASK-022 | završeno (PR #9) | IoU rasta, downwind elipsa, `growth_gate` |
| TASK-023 | završeno (PR #12) | linije, observation bez prognoze, statistika §4, zaštite |
| TASK-024 | završeno (PR #11) | CA: napredak, ćelije linije, prihvat §5, opisni real-case test |
| TASK-025 | završeno (ADR-030) | odluke zapisane; implementacija opcija u TASK-023/024 |
| TASK-026 | faza 1 završena: gate PASS, WAF 0.10 / ROS 1.0 zamrznut, VALIDATION jednom (ADR-031, PR #17 spojen); faza 2 završena: nijedan od šest primarnih testova ne odbacuje, PPO se ne razlikuje od nasumične linije ni od najbolje heuristike (ADR-032, PR #18 spojen); faza 3 uz nalog | korisnikove odluke (glavni simulator, CA observation) → faza 3 CA trening (ADR-030 §7) |
| TASK-027 | završeno (PR #15) | duplikat uklonjen (98 TRAIN, ADR-030 §6); FEDS `t` = prolaz u lokalnom sunčevom vremenu → UTC po dužini (dopuna ADR-030, [dokazi](research/SIMFIRE_ENVIRONMENT.md)); novi gridMET sha256 `7a51aadd…`; RNG reset riješen |


## Aktivni prioritet — 2026-11-04 (noćni rad, koraci 5–8)

TASK-019 je izveden do kraja: ulazi su reproducirani, dijagnoza i preregistrovana 3×3
mreža (ADR-023) nisu dale prolaz; gate je zamrznut kao FAIL_exploratory (ADR-024).
Validation je skoriran jednom po zapisu. TASK-020 je pojednostavljen u ADR-025 (jedinica =
smjena ekipe od 20 ljudi, linija od 7 ćelija, bez gradnje kroz vrijeme). TASK-005/006 su
izvedeni kao mala eksploratorna studija na free-burn stress zapisu (ADR-026); rezultati su
u [policy benchmarku](../reports/real-fire-data/feds-simfire-policy-benchmark-v1.json).

| ID | Stanje | Sljedeće |
| --- | --- | --- |
| TASK-019 | završeno, gate FAIL | timski odlučiti o growth-aware gateu ili modelu zaustavljanja/gašenja prije bilo kakve tvrdnje o kalibraciji |
| TASK-020 | ADR-025 minimum | gradnja linije kroz vrijeme, 16 sektora, više jedinica po odluci |
| TASK-005/006 | eksploratorno izvedeno | više seedova/koraka, observation koji vidi buduće rastuće dijelove fronta, opcija više linija po 12h |
| TASK-007 | nije rađeno | ablacija prioritetnih područja (prvo izbačeno zbog vremena) |
| TASK-009 | čeka | grafikoni i poster; `scripts/plot_budget_benchmark.py` daje osnovni grafikon |

## Prioritet — 2026-11-03 (historijski)

ADR-016/018 definišu SimFire/FEDS pravac i prošireni, unaprijed spremljeni FPA-FOD
candidate frame. Originalna kohorta ne prolazi (19/40 train, 7/20 validation); prošireni
okvir daje 99/208 train i 20/56 validation sa punih 48h referenci, pa data-coverage
gate prolazi. TRAIN no-op ekran je zatim izvršen na svih 99 slučajeva i pao prema
persistence/elipsa referencama (ADR-022). Sljedeći posao je dijagnostika i ponovljeni
TRAIN-only gate; benchmark PPO ostaje blokiran. Tehnički PPO smoke je dostupan.

Napor je okvirni agentov prijedlog u aktivnim radnim satima, bez roka i dodjele članovima.

| ID | Prioritet / stanje | Isporuka i provjera | Napor |
| --- | --- | --- | --- |
| TASK-001 | P0 završeno | znanje, izvori, rubrika, specs, status; AC-001 | bootstrap |
| TASK-002 | P0 završeno | synthetic budžet/no-op/damage + testovi; AC-002..003 | bootstrap |
| TASK-003 | P0 završeno | paired baselines, manifest/CSV/SVG, replay; AC-004..005 | bootstrap |
| TASK-004 | runtime završeno; research gate djelimičan | build, oba modela, seed/replay i budžetski no-op provjereni; AC-006 | ostvareno |
| TASK-013 | završeno: podrška handoffu | OKF repo bundle, ulazi/navigacija, održavanje, validator/testovi/CI | ostvareno |
| TASK-012 | zatvoreno za aktivni plan | aktivni izvor je SimFire + FPA-FOD/FEDS prema ADR-016; raniji Canada/CFSDS izbor je historijski i odvojen | ostvareno |
| TASK-014 | lokalno završeno 2026-10-30; drugi host nije provjeren | moderni `.venv` i odvojeni legacy Docker izgrađeni; package/source/image hashovi i smoke/inference receipt zapisani | ostvareno lokalno |
| TASK-015 | P0, djelimično završeno | odabrana CFSDS putanja; 44 preliminarna compact-crop kandidata podijeljena 20/9/15; tri train slučaja su pokrenuta, jedan je odbijen zbog water/nonfuel ćelija; treba fuel-vintage, suppression i vremenski QC prije benchmarka | 2–4 h + data QC |
| TASK-004c | P0, djelimično | multi-cell C++ početni state radi; preostaje kumulativna šteta i terminalni razlog containment naspram isteka weather horizonta za RL evaluator | 3–6 h |
| TASK-017 | završeno 2026-10-30 | `InitialState.csv` uvozi raniji scar i više aktivnih ćelija; fixture i stvarni `2018_747` C++ import/replay su uspješni | ostvareno |
| TASK-018 | P0 završeno 2026-11-03 | Lokalno checksum-verifikovati FEDS, ponoviti originalnu kohortu (19/7 FAIL), auditovati unaprijed definisani širi frame (99/20 PASS), izvesti 119 full-48h episode zapisa; test 2024 zatvoren | ostvareno |
| TASK-019 | P0 follow-up nakon screen-a | Kohortni no-op screen je završen (99/99; 8 WAF); gate FAIL prema persistence/elipsi. Dijagnosticirati shared forcing/raster/SimFire odgovor i ponoviti isti TRAIN gate | 4–8 h + model QC |
| TASK-020 | P0 poslije no-op gatea | Fireline build-over-time, wait/16 front sektora, 20 ljudi × 8h i 0/1/2/4 smjene; precizna potrošnja i nastavak nakon praznog budžeta | zavisi od rollout mjerenja |
| TASK-016 | P0, tri pilot konverzije; no-action gate nije prošao | FireCase JSON→raster/weather→Cell2Fire radi; tri train-only replaya šire 66/237/73 ha prema 15.39/12.15/12.15 ha; jedan kandidat odbijen na fuel provjeri; prvo ulazni QC i dijagnostika širenja, bez fine-tuninga | 6–12 h + GIS/model |
| TASK-004b | historijski prijedlog; superseded ADR-016 | Raniji SimFire fallback spike je zamijenjen aktivnim TASK-018/019 tokom | — |
| TASK-005 | P1 nakon gatea | budžetski adapter + frozen benchmark + cijena 10 rollouta | 3–6 h |
| TASK-006 | P1 | 3 training seeda, fine-tuning po B, matched controls, hierarchical CI; AC-007 | zavisi od mjerenja |
| TASK-007 | P1 nakon minimuma | priority weight ablation, ukupna vs priority šteta; AC-008 | 4–8 h + compute |
| TASK-008 | P2 | joint budget features/weight transfer i ablation bez njih | samo uz prostor |
| TASK-009 | P1 predaja | glavni grafikoni, poster, interpretacija i usmeni | 4–8 h |

Aktivni redoslijed po ADR-022: dijagnostika neuspjelog TASK-019 no-op screen-a→mali
zajednički kandidat set i ponavljanje TRAIN gatea→tek nakon prolaza i zamrzavanja
parametara preuzimanje validation rastera→definicija matched akcija/heuristika/PPO
benchmarka→završno otvaranje test split-a. Firehose TASK-004c,
CFSDS TASK-015/016 i njihovi adapteri ne prenose se automatski.

Historijski redoslijed ispod čuva TASK-012/014/015/004c/017/016 nalaze iz CFSDS/
Cell2Fire pravca. ADR-016 je novija odluka i ima prednost za aktivni benchmark.
Ne počinjati fine-tuning dok se ne izmjere rollout/training trošak i zamrzne test ID skup.
Historijski TASK-011a/011b ostaje opcion i iza glavnog simulator gatea.
Nema obaveze implementacije svakog proširenja: glavni minimum i kvalitet evaluacije imaju prednost.

TASK-010 (P2 minor, ~15 min): make malformed root JSON config (`null`, list) return
ValueError/CLI usage error rather than traceback. Test first. Does not block valid runs.

TASK-011 (P1 ograničena historijska provjera; poslije TASK-004c, nije novi preduslov
za svako RL poređenje): izvori i mali uzorci već su pregledani; vidjeti
research/REAL_FIRE_DATASETS.md i reports/real-fire-data/.

- 011a: Dogrib vremenski/prostorni/provenance alignment, nonfuel neslaganja i kratki
  simulator-only replay. Prihvat: isti početni perimetar, domen i završni trenutak,
  documented weather/timezone, IoU/F1/area error uz seedove; bez tvrdnje o nezavisnoj
  generalizaciji i bez tihe kalibracije na testu. Prvo timebox 2–4 h za izvedivost.
- 011b: 3–5 drugih CFSDS događaja samo ako se mogu pripremiti kompletni FBP/terrain
  i weather inputi; event holdout prije tuninga, provjera rasterskih oznaka i licence.
  Prvo timebox 2–4 h za izvedivost; ako inputi nisu dostupni, dokumentovati budući rad.
- Ne pretvarati temu u novi model predikcije širenja i ne preuzimati WildfireSpreadTS
  arhivu od 48.4 GB radi početne provjere.

TASK-012 je zatvoren u ranijem CFSDS tracku; ADR-016 sada usmjerava aktivni benchmark.
FireSpread_MedEU/EFFIS ostaju moguća kasnija regionalna studija jer evropski NFFL kodovi
ne ulaze direktno u kanadski simulator. Agentove akcije i nagrade generiše simulator;
opaženi perimetri nisu oznake najboljeg gašenja.

TASK-014 (P0 environment reproduction) je lokalno PASS: macOS ARM64/Python 3.12.4
moderni project venv, Linux ARM64/Python 3.8 legacy Docker i GIS paketi. Testovi, strict
knowledge checker, CLI, GIS reprojection smoke, moderni PPO smoke i 12 Firehose inference
slučajeva su u reports/environment-setup/. Drugi OS/arch nije provjeren.

TASK-015 (P0 input/cohort quality): geometrijski screen za 2014–2024 zadržao najviše pet
candidate slučajeva po godini: 20 train, 9 validation, 15 test. To nije iscrpan spisak
niti finalni benchmark. Pripremiti FBP 2019/2024 vintages za kasnije godine, provjeriti
fuel/terrain/weather poravnanje na više train cropova, spojiti suppression dokaze, pa
tek onda zaključati heldout event IDs.

TASK-017 je završen za početni historical state bridge. `InitialState.csv` prenosi ranije
opožarene ćelije (`burnt`) i više aktivnih front ćelija (`burning`). Fixture i stvarni
`2018_747` import/reset prošli su u C++; ostatak cumulative-damage/terminal-state praćenja
je TASK-004c.

TASK-016 sada ima tri FireCase konverzije i tri no-action train replaya (`2018_747`,
`2018_241`, `2018_1770`); za prvi je dodatno urađeno šest seedova. Sva tri odstupaju od
dnevnog CFSDS cilja, a predikcije dotiču rub modelskog prozora. `2014_538` je odbijen jer
neke historijske ćelije mapiraju na water/nonfuel. Suppression status ostaje nepoznat.
Prije RL benchmarka provjeriti gorivo, vrijeme, FBP parametre i extent; kalibraciju raditi
samo na train/calibration eventima.
