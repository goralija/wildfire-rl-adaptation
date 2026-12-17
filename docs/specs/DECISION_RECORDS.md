---
type: Decision Log
title: Odluke (append-only)
---
# Odluke (append-only)

## ADR-001 — trajna projektna memorija u repozitoriju, accepted 2026-10-28
Korisnik traži lak nastavak. Biramo Markdown, JSON konfiguracije/manifeste i mali Python
paket. Alternativa vanjska baza/servis uvodi održavanje bez koristi u početku.
Privatni originali ostaju ignorisani; javni sažetak čuva relevantne zahtjeve.

## ADR-002 — Firehose kao kandidat, synthetic samo za pilot, provisional 2026-10-28
Cell2Fire nije obavezan. Zadržavamo mogućnost postojećih težina, ali legacy setup,
fiksni seed i interaktivni fork moraju proći TASK-004. SimFire je fallback, ne automatski
bolji izbor. Trošak pogrešne odluke ograničen je feasibility timeboxom.

## ADR-003 — intervencija i pošteno računovodstvo, accepted for pilot 2026-10-28
Jedna ćelija, trajni tretman, cost=1, no-op=N; B potrošen ne završava epizodu.
Ever-burned je trajni damage; time-limit je truncation, ne containment.
Glavni backend mora eksplicitno dokazati istu semantiku ili dokumentovati razliku.

## ADR-004 — dva odvojena environmenta, accepted 2026-10-28
Moderni optional Gymnasium/SB3 smoke odvojen od legacy Firehose reprodukcije.
Ne pokušavati tiho učitavanje SB3 1.5.0 težina u novi Dict env i 401 akciju.
Glavni minimalni pristup zadržava arhitekturu i fine-tunira po B; budget-conditioned
model je dodatni pravac nakon definisane migracije i kontrola.

## ADR-005 — lokalni završetak bez remote promjena, accepted for bootstrap 2026-10-28
Repo je prazan. Pravimo lokalnu baznu historiju i izolovanu feature granu, commit i
bundle. Ne kreiramo remote main, PR ili cloud zadatke bez naloga za objavu.
Posljedica: GitHub ostaje prazan dok se grana ne objavi; lokalni rezultat je pregledljiv.

## Otvorene odluke
OD-001: licenca našeg koda i redistribucija mapa/modela.
OD-002: deadline, compute i glavni matriks nakon runtime mjerenja.
OD-003: legacy runtime ili migracija težina; no-op learned ili prisilni wrapper.
OD-004: prostorni/meteorološki test split i granica tvrdnji o generalizaciji.

## ADR-006 — Firehose runtime potvrđen, accepted 2026-10-28
Nastavak ADR-002/004: izvorni fork kompajliran je i oba postojeća 20×20 checkpointa
izvršena su bez treniranja. Zadržavamo Firehose za narednu fazu; promjena simulatora
sada nije opravdana. Legacy okruženje je odvojeni Docker image (Python 3.8 / SB3 1.5),
moderni .venv ostaje za sintetički pilot. Probe čuva 400-action glavu i RGB opažanje;
budžet nameće forced no-op, pa još ne uči vrijeme intervencije.

Runtime PASS nije research-ready: dokazani reset/cumulative-damage problem i spajanje
active/burnt stanja zahtijevaju TASK-004c. Ne koristiti upstream done za containment.
Dataset se za početak sastoji od pinovanih map/terrain/weather inputa i scenarija;
RL iskustvo generiše simulator. Nema obaveze skupljanja označenih intervencija ili
regionalnog GIS-a. Raw data/weights i Docker image ostaju lokalni dok licence nisu provjerene.

## ADR-007 — historijski podaci imaju zasebnu validacijsku ulogu, accepted 2026-10-28
Korisnik je ispravno razdvojio simulator inpute od dataseta opaženih požara i tražio
dobar stvarni dataset. Osnovno istraživačko pitanje ostaje adaptacija politike unutar
simulatora; ne uvodimo obavezu supervised labela intervencija ili novu forecasting temu.

Preporučen početak je Dogrib 2001 sa opaženim scarom i pripremljenim Cell2Fire inputima;
zatim mali CFSDS podskup za nezavisnije događaje, uslovno dostupnim kompletnim inputima.
Izbor konkretnog holdout skupa je provisional. Mali uzorci su preuzeti i pregledani,
ali fizička validacija nije izvršena. Dogrib dijeli fuel/elevation blok s Firehose
Sub20, pa služi kao povezana referenca/kalibracijski slučaj, ne nezavisan test.

Historijski ishodi ne identifikuju ishode novih RL intervencija. Mjerenje sličnosti
požara odvajamo od paired policy benchmarka. Event split i vremenski alignment
preduslovi su za vanjske tvrdnje, ne razlog da odgađamo popravku TASK-004c.
Pinovati CFSDS fajlove: rad opisuje 180 m v1, pregledani v1_1 uzorak ima 90 m.
Raw ostaje ignorisan, manifesti/hashovi/profili i odluke idu u Git. Detalji i
ograničenja: research/REAL_FIRE_DATASETS.md; implementacija provjere je TASK-011.

## ADR-008 — objava grane i PR za timski handoff, accepted 2026-10-28
Korisnik je sada izričito zatražio commit, PR cijelog dosadašnjeg rada i handoff
za kolegu. Time je odobrena remote objava koja je u ADR-005 bila odgođena.
GitHub repo je i dalje prazan: objaviti postojeći prazni bazni commit kao `main`,
zatim `feature/project-bootstrap` sa cjelokupnim radom i otvoriti PR prema mainu.
Ne mergeati PR automatski. Sačuvati historiju, postojeći worktree i lokalne artefakte.

HANDOFF.md daje prenosive upute bez Harunovih lokalnih putanja/okruženja. Objavljuju
se naš kod, dokumentacija, mali rezultati i manifesti. Raw podaci, težine, treći repo,
image, .venv i privatni originali ostaju izvan Gita. Ovo nije izbor licence za tim
niti dozvola za redistribuciju tuđih modela/podataka. Sljedeći tehnički posao ostaje TASK-004c.

## ADR-009 — dataset refinement je prvi projektni korak, accepted 2026-10-28
Korisnik je nakon handoffa ukazao da uloga, izbor i obim podataka nisu do kraja
usaglašeni. Raniji handoff je pomiješao poznati sljedeći tehnički posao sa sljedećim
projektnim korakom. Ovo zamjenjuje redoslijed iz ADR-007/008 gdje se može čitati
da TASK-004c treba odmah početi, prije refinementa.

Prvi fokus je TASK-012: dokumentovati i usaglasiti uloge simulator inputa, RL iskustva
i stvarnih referenci, izbor/obim, mapiranje na model, scenarije/splitove i metrike.
Dogrib/CFSDS preporuke ostaju provisional; preuzimanje/profilisanje nije konačan izbor
ili spreman evaluacijski dataset. Ovaj zapis usvaja redoslijed, ne zatvara te odluke.
TASK-004c ostaje poznati tehnički nastavak prema usaglašenom obimu i preduslov glavne
evaluacije postojećeg pristupa. Runtime nalazi i svi raniji dokazi ostaju važeći.

## ADR-010 — repo kao OKF 0.2 knowledge bundle, accepted 2026-10-28
Korisnik je zatražio samostalnu bazu znanja u repozitoriju, OKF 0.2 i agent onboarding,
u istom PR-u. Biramo repo root kao bundle root: postojeći docs/reports ostaju kanonski
koncepti, dodaju se typed frontmatter, lowercase indeksi, root log i knowledge playbookovi.
Ne pravimo paralelne kopije cijelog docs stabla niti vanjski servis/MCP kao preduslov.

Root index/AGENTS usmjeravaju čitanje; mali CLAUDE/GEMINI/Copilot ulazi dijele ista
pravila. Spec pin je GoogleCloudPlatform/open-knowledge-format commit ad30107c….
Validator i odvojeni CI knowledge job provjeravaju strukturu i projektne lokalne
linkove/dostupnost; PyYAML je samo alatna zavisnost, osnovni engine ostaje bez nje.
Migracija ne dodaje izmišljenu provenance, ljudsku potvrdu ili naučnu verifikaciju.

TASK-012 ostaje prvi istraživački korak; dataset odluke su otvorene. Raw/težine,
treći repo, environmenti i privatni originali ostaju van bundlea uz recovery manifeste.
Lokalni START_HERE/backup i chat nisu izvor istine ili preduslov za novog saradnika.

## ADR-011 — glavni klon direktno u mpvi, accepted 2026-10-28
Korisnik traži da mpvi bude klon, worktree-i u mpvi/.worktrees i lokalni ignorisani
prostor za fajlove koji ne pripadaju Git historiji. Postojeći glavni Git direktorij
promovišemo iz repository/ u root, a postojeći PR checkout selimo Git move/repair
postupkom. Grane, commitovi i PR ostaju isti; main se ne mergea tim zahvatom.

`.worktrees/` i `.local/` su versionisano ignorisani u feature grani. Dok main još
nema projektnu .gitignore, lokalni info/exclude čuva iste granice. Postojeći backup-i
i lokalni ulazni fajl sele u .local, a originalni ignored podaci/modeli/venv ostaju
uz isti worktree. Python apsolutne putanje treba uskladiti i provjeriti testovima.
Kanonski runbook je knowledge/workspace-layout.md. TASK-012 ostaje prvi istraživački posao.

## TASK-012 istraživački prijedlog — 2026-10-30, usaglašavanje čeka

Desk review je dopunjen CFSDS v1.1 evaluacijom iz 2026, zvaničnim izvorima za fuel
mape i Alberta historijske perimetre. Preporuka je zadržati glavno pitanje na
Firehose/Cell2Fire i kompatibilnoj Sub20 mapi; RL iskustvo generisati online u
simulatoru. Dogrib bi bio samo povezan, opcioni sanity-check; CFSDS opcioni dnevni
model-verification track nakon provjere kompletnosti inputa i vremena.

Ovo je istraživački prijedlog, **nije ADR prihvatanja dataseta**. Tim još treba
usaglasiti obim; nema izabranog historijskog uzorka, train/test manifest ili tvrdnje
o prostornoj generalizaciji. Detalji, izvori, potrebni environmenti, otvorena pitanja
i predloženi TASK-014/015 su u `docs/research/REAL_FIRE_DATASETS.md` i backlogu.
ADR-009 ostaje važeći za redoslijed: refinement/upravljanje podacima prije TASK-004c.

## TASK-012 addendum — real-derived training scenarios i multi-cell initial state, 2026-10-30

Korisnik je dodatno precizirao da RL scenariji trebaju biti zasnovani na stvarnim
požarima/raspodjelama, a ne samo postojećim synthetic mapama, te da se historijski
događaji koriste i za provjeru. Ovo pojašnjava projektni cilj. Ne potvrđuje konačan
izbor geografije, dataseta, licencu, fire IDs ili test split.

Pregledani kandidati zavise od modela/geografije: CFSDS v1.1 (Kanada, 5,435 događaja,
90 m) najbolje odgovara postojećem Canadian FBP/Cell2Fire; FireSpread_MedEU v2
(Evropa/Mediteran, 103 događaja, 320 približno 3 m koraka) ima detaljnije progresijske
granice ali nema Canadian FBP mapu. Dogrib je formatni primjer i dijeli teren sa Firehose
Sub20; nije nezavisan spatial holdout. Zenodo zapis za FireSpread_MedEU ne prikazuje
dataset-license polje, pa se licenca arhive mora potvrditi odvojeno od CC-BY članka.

Izvorni kod je pregledan i pokazuje važan feasibility gate: trenutni C++ `Ignitions.csv`
parser uzima jednu početnu ćeliju po simulacijskoj godini. Više redova iz Python helpera
ne predstavljaju istovremeno višepikselni front. Historijski day n-1→day n replay zato
zahtijeva TASK-004c adapter i TASK-017 multi-cell initial-state podršku prije TASK-016
geospatial konvertera. Uz to postojeći provjereni PPO je 20×20/400 akcija (100 m po
ćeliji ≈400 ha), pa ne pokriva cijeli veliki požar bez izričitog crop/state-boundary plana.

Odvajamo: (1) real-derived uslove za online RL scenarije, (2) target history za no-action
spatial check, i (3) simulated counterfactual policy comparison. Ne zaključivati da bi
agenta u stvarnosti sigurno izgorjelo manje; taj rezultat važio bi samo za Cell2Fire
parametre i njegovu apstraktnu ćelijsku intervenciju. Source/geography recommendation i
koraci su u `docs/research/REAL_CASE_PIPELINE.md`, `REAL_FIRE_DATASETS.md`, TASK-015/017/016.

## TASK-012 BiH spatial-screen addendum — 2026-10-30

FireSpread_MedEU v2 je lokalno preuzet samo za prostorni pregled (ZIP je pod Git-ignorisanom
`data/raw/`; checksum i screening metod su u `reports/real-fire-data/medeu-spatial-screen.json`).
Presjek sa Natural Earth 1:110m granicom našao je 7 prvih EFFIS kandidata koji dodiruju
BiH; preciznu lokaciju još treba potvrditi službenim EFFIS podacima/preciznijom granicom.
`EFFIS_id=205938` je kvalitetan svakodnevni historical reference, ali puni obuhvat je oko
4.14×4.18 km. `EFFIS_id=43482` je manji po površini, ali bounding extent 2.56×1.71 km.
Oba prelaze postojeći 20×20/100m policy window u barem jednoj dimenziji.

Dodatna lokalna provjera je preuzela EFFIS European Fuel Map 2017 i presjekla je s
finalnim poligonima `205938` i `43482`. Raster je 250 m EPSG:3035, NFFL/Anderson kodovi;
obuhvaćeni su kodovi 4/5/9 uz no-data za `205938`, te 3/5 za `43482`. EFFIS web licenca
kaže CC BY 4.0 za EU-owned sadržaj osim posebnih napomena; zadržati slojsku provenance,
citat i prerade. Ovo pronalazi gorivni izvor, ali ne zatvara simulator izbor: postojeći
Firehose C++ build je Canadian FBP i ne može direktno uzeti EFFIS NFFL kodove. FIRE-RES
100 m/Scott–Burgan karta je kandidat za provjeru, ali njena BiH pokrivenost, izvoz i
uslovi nisu potvrđeni; ne tretirati je kao spreman input.

Stoga nema jedinstvene dataset preporuke: CFSDS je putanja za reuse postojećeg Canadian
FBP/Cell2Fire; MedEU je putanja ako je važnija BiH geografija, uz prethodni izbor i
validaciju regionalnog fuel/spread modela, ZIP license provjeru, event location potvrdu
i novu grid/agent scale odluku. Dnevne granice su no-action/model targets, ne akcijske
etikete. Ovaj nalaz ne potvrđuje fizičku tačnost, trening ili RL prednost. Dataset izbor
je i dalje prijedlog koji čeka timsku odluku.

## ADR-013 — odabir glavne real-fire putanje, accepted 2026-10-30

Korisnik je izričito rekao da geografija nije ograničenje i da treba uzeti izvor koji
najbolje odgovara postojećem simulatoru i omogućava bolje scenarije/testne prikaze.
Odabrana je **Canada + Canadian Fire Spread Dataset (CFSDS) v1.1 + Canadian FBP /
Cell2Fire**. CFSDS daje mnogo stvarnih kanadskih požara s dnevnim satelitski procijenjenim
danom gorenja; postojeći simulator već koristi Canadian FBP gorivne klase. FireSpread_MedEU
i EFFIS ostaju mogući zaseban BiH track, ali njihovi NFFL kodovi nisu direktan input
trenutnom simulatoru i tražili bi drugi ili prošireni model.

Historijski target ostaje odvojen od agentovog ulaza i nagrade. Trening iskustvo generiše
simulator na stvarno izvedenim uslovima; sljedeća opažena granica služi no-action
reality-checku. Izbor ne znači da CFSDS target predstavlja satni ground truth niti daje
odgovor šta bi se desilo pod novom RL akcijom. Raw arhive i teži GeoTIFF-ovi ostaju
ignorirani od Git-a; commitujemo kod, provenance, hashove i sažete nalaze.

Početni geometrijski cohort screen drži do pet kandidata godišnje iz 2014–2024 (20 train,
9 validation, 15 test), podijeljene po godini cijelog požara. Ovo je preliminarna lista,
neiscrpna i ne znači da su fuel/weather/suppression svi provjereni ili da je test skup
zamrznut. Prvi train pilot je `2018_747`, target 16.08.2018. Službeni FBP 2014b fuel
vintage kompatibilan je s ovim pilotom, ali 2019/2024 slojevi i event suppression metadata
su potrebni prije šire validacije.

Pilot je konvertovan i pokrenut šest puta u C++ no-action režimu (seedovi 123–128). Svih šest
runova dalo je identičnu mapu od 66 ha novog gorenja prema CFSDS cilju 15.39 ha, IoU=0.2187,
te je dotaklo 19 ćelija ruba 2×2 km prozora; vrijeme simulacije se razlikovalo. Status gašenja je nepoznat. Zato je to mismatch dijagnostika;
ne smije se kalibrisati/validirati na ovom jednom događaju niti koristiti kao dokaz
prednosti agenta. Glavni trening čeka više train-only replaya, input/domain provjere,
preostali terminal/damage adapter i zamrznut event holdout.

Evidence: `data/manifests/cfsds-v1_1-pilot-cohort.json`,
`reports/real-fire-data/2018_747-case.json`,
`reports/real-fire-data/2018_747-day228-replay.json` i `.png` karta.

## ADR-014 — multi-cell initial-state importer i pilot replay, accepted 2026-10-30

TASK-017 je implementiran lokalno kao patch prema pinovanom Firehose/Cell2Fire sourceu.
`InitialState.csv` sadrži one-based row-major `ncell` i odvojeno `burnt` ili `burning`
stanje; C++ učita scar i istovremeni front, Python wrapper čuva ekvivalentno stanje.
Patch/image nisu upstream izmjena i ostaju dokumentovani s checksumom. Potvrđeni su mali
fixture (1 scar + 2 front ćelije) i pravi `2018_747` ulaz (175 scar + 31 front ćelija).

TASK-016 FireCase builder je izgradio poravnate 20×20/100m fuel/DEM/slope/aspect/weather/
initial-state fajlove, a target raster je ostao u zasebnoj `truth/` fascikli. Šest C++ no-action
replaya uspješno se izvršilo bez RL treninga i bez intervencija; svih šest imalo je isti završni raster. `--fire-map` opcija sada
prihvata case mapu, a CSV converter koristi LF redove zbog strogog C++ zaglavlja.

Preostali rizik: prognoza znatno veća od opaženog može biti posljedica nepoznatog gašenja,
weather/FWI ulaza, kalibracije/ROS, male karte ili modela; jedan rezultat ih ne razdvaja.
Dok se mismatch ne razjasni kroz više train događaja/seedova, simulator nema physical
validation gate za policy benefit. Originalni 20×20 pretrained agent i budžetski adapter
nisu trenirani/poređeni na ovom pilotu.

## ADR-015 — no-action gate je obavezan prije treniranja, accepted 2026-10-30

Nakon početnog CFSDS pilota izvršena su još dva train day-paira `2018_241` i
`2018_1770`, oba bez intervencija i sa početnim stanjem učitanim u C++. Rezultati su
237 ha prema 12.153 ha (IoU .0376) i 73 ha prema 12.151 ha (IoU .1361); oba dotaknu
rub 20×20 mreže. `2018_747` ostaje 66 ha prema 15.387 ha (IoU .2187; šest seedova).
No-warmup replayi su ponovili glavne rezultate, pa početnih 20 simulator-minuta nije
uzrok prekomjernog širenja.

Geometrijski prihvatljiv train kandidat `2014_538` konverter odbija prije simulacije:
historijska scar/front/target ćelija pada na Water ili Non-fuel u FBP 2014b sloju.
To potvrđuje da geometrijski crop screen nije dovoljan i da kohortu treba dodatno
filtrirati gorivom, vremenom, FBP parametrima i stanjem domene.

**Odluka:** ne pokretati fine-tuning ili heldout policy poređenja dok no-action razlika
ne bude dijagnosticirana na train slučajevima i dok TASK-004c terminal/damage mjerenje
ne bude dovršeno. Historijski suppression status ostaje nepoznat; CFSDS je satelitski
interpolisani dnevni target, zato rezultat nije sam po sebi dokaz greške Cell2Firea.
Evidence: `reports/real-fire-data/2018_241-day227-replay.json`,
`2018_1770-day224-replay.json`, `2014_538-fuel-rejection.json` i
`reports/real-fire-data/README.md`.

## ADR-016 — SimFire/FEDS benchmark i pre-agent crosswalk gate, accepted 2026-11-03

Korisnik je promijenio aktivni benchmark pravac: koristiti SimFire kao zajednički
simulator, postojeću FPA-FOD incidentnu kohortu spojiti sa FEDS-CONUS vremenskim
obodima, a FLE/ICS-209 koristiti kao post-hoc operativni kontekst. Test ostaje zatvoren.
Ova odluka superseduje ADR-013 kao aktivni plan za novu benchmark granu; raniji CFSDS/
Cell2Fire rezultati ostaju sačuvani kao historijska, odvojena putanja.

Prije porta simulatora ili treniranja važi fiksni crosswalk gate: najmanje 20 train i
8 validation požara moraju imati najmanje dva uzastopna FEDS stanja na 12h koraku.
Join koristi samo FPA-FOD discovery date, izvornu tačku i FEDS `t_st`; 3 km je fiksna
prostorna tolerancija, a datum prozor je -1/+2 dana. Završna površina/obod, FLE ishodi
i test događaji ne biraju FEDS ID. Spajanje ostaje provisional jer FPA tačka i datum
imaju nepoznatu event-level nesigurnost.

Audit 2026-11-03 našao je 17/40 train slučajeva sa jedinstvenim FEDS događajem; svih
17 ima ≥2 uzastopna stanja i ≥5 poludnevnih stanja. Validation ima 12/20 sa istim
vremenskim minimumom. Zato prag validation=8 prolazi, ali train=20 pada i cijeli gate
je **FAIL**. FLE summary je spojen za 0/40 train i 13/20 validation slučajeva; dostupni
ArcGIS rezultat je grupisani incidentni sažetak, ne line-level geometrija. SimFire
adapter, no-op gate, budžetske akcije i PPO nisu implementirani niti pokrenuti.

**Posljedica:** zaustaviti se prije agenta. Sljedeći posao je train-only refiniranje
FPA-FOD kohorte pod istim join pravilom, bez pristupa testu; ako se kohorta ili pravilo
moraju promijeniti, dodati novu odluku prije izmjene. FEDS-MTBS može biti zaseban,
endpoint-conditioned prikaz jer koristi konačni MTBS obod; ne predstavljati ga kao
nezavisnu zamjenu za FEDS-CONUS no-action gate. Dok se FLE stari ID-jevi ne razriješe,
sve politike dobijaju jednake standardne budžete i ne tvrdi se uzročna efikasnost
konkretne historijske linije.

Evidence: [FPA↔FEDS↔FLE crosswalk audit](../research/FPA_FEDS_CROSSWALK.md),
[kombinovani JSON](../../reports/real-fire-data/fpa-feds-fle-crosswalk-v1.json),
[train/validation manifest](../../data/manifests/fireline-benchmark-cohort-v1.json).

## ADR-017 — strogi početni FEDS join i potvrda data gatea, recorded 2026-11-03

Prva eksplorativna crosswalk provjera je našla 17/40 train i 12/20 validation
slučajeva, ali je dozvoljavala da FEDS obod priđe FPA-FOD tački bilo kada u toku
požara. To nije dovoljno pouzdano za izbor početnog stanja simulatora. Ovaj ADR
bilježi stroži kriterij koji je primijenjen u ovom auditu (nije promjena korisnički
odobrenih pragova): kandidat mora imati barem jedan obod najviše 3 km od FPA-FOD tačke
između FEDS `t_st` i `t_st + 24 h` uključivo, uz isti FEDS start-date prozor -1/+2 dana
i jedinstveno poklapanje. Potom mora imati najmanje dva uzastopna 12h stanja. Pragovi
ostaju 20 train / 8 validation; završni obodi/površine i test i dalje su zabranjeni za
izbor kandidata.

Strogi audit nalazi 13/40 train i 7/20 validation događaja. Gate je **FAIL za oba
splita**. Train je manji od praga za 7, validation za 1. Validation rezultat je
deterministički izveden iz prethodno sačuvanog izvještaja kandidata: najranije vrijeme
unutar radiusa dovoljno je da primijeni novo 24h pravilo bez pristupa testu. Novi
mrežni upit nije uspio zbog nedostupnog Zenodo DNS-a; izvorni kandidatski izvještaj je
sačuvan i način postfiltriranja zabilježen. Ograničenje je evidentirano u izvještaju.

**Posljedica:** ne implementirati SimFire adapter niti pokretati no-op poređenje ili
trening dok nova, unaprijed definisana train/validation kohorta ili drugi izvor ne
zadovolji pragove. Ne podešavati radius, datum prozor ili prag na osnovu ishoda. Test
ostaje zatvoren. Potrebna je nova odluka prije izmjene splita ili eksperimentalnog
ugovora.

Evidence: [strogi FEDS crosswalk](../research/FPA_FEDS_CROSSWALK.md),
[combined JSON](../../reports/real-fire-data/fpa-feds-fle-crosswalk-v1.json),
[sačuvani kandidati](../../reports/real-fire-data/fpa-feds-fle-crosswalk-validation-candidate-search-v1.json).

## ADR-018 — prošireni FPA-FOD candidate frame nakon lokalnog crosswalk audita, provisional 2026-11-03

Kompletne FEDS `lf_perimeter` arhive za 2018, 2019. i 2023. preuzete su u ignorisani
`.local/` i provjerene službenim MD5 checksumima. Ponovljeni audit prvobitne 60-case
kohorte nalazi 19/40 train i 7/20 validation; prag 20/8 ostaje nepromijenjen i stari
uzorak zato ne prolazi.

Da se izbjegne proizvoljno dodavanje jednog požara nakon gledanja FEDS ishoda, aktivni
feasibility frame uzima sve redove iz unaprijed sačuvanih FPA-FOD screenova za iste
godine i split po požar-godini: 208 train 2018/2019, 56 validation 2023. Screen pravilo
je poznata lokacija/datum, MTBS ID, deset zapadnih država i prijavljena završna površina
≥5.000 acres. Posljednja dva ograničenja čine uzorak selektovanim za velike požare;
prijavljena površina ne bira FEDS fireID, ne ulazi u policy input/reward i nije metrika
benchmarka.

Pod istim ranijim vremensko-prostornim FEDS joinom, 99/208 train i 20/56 validation
kandidata imaju jedinstven match i najmanje dva uzastopna 12h stanja. Svih 119 imaju
pet očekivanih 12h stanja od početnog opažanja do +48h, pa širi frame prolazi pre-agent
coverage gate. FPA/FEDS mapiranje ostaje provisional zbog nesigurne incidentne tačke i
vremena; FEDS obodi su satelitske procjene. Test 2024 nije preuzet ni učitan.

**Posljedica:** nastaviti samo na širem, jasno označenom candidate frame-u do train-only
no-op replay gatea. Originalni 60-case rezultat i dalje je sačuvan i ne prolazi. Ne
počinjati PPO trening dok SimFire no-op ne uporedi observed growth s persistence i
elipsnom referencom te ne prođe map-boundary/QC provjere. Ovaj ADR mijenja cohort frame,
ne pragove, join pravilo, test pristup ni zaključak da benchmark rezultat važi unutar
simulatora, a ne kao stvarna causalna korist.

Evidence: [kandidat-frame manifest](../../data/manifests/fpa-feds-candidate-frame-v1.json),
[119-case episode manifest](../../data/manifests/feds-episode-cohort-v1.json),
[novi crosswalk](../../reports/real-fire-data/fpa-feds-candidate-frame-crosswalk-v1.json),
[originalna kohorta lokalno ponovljena](../../reports/real-fire-data/fpa-feds-original-cohort-crosswalk-local-v1.json),
[FEDS/SimFire environment record](../research/SIMFIRE_ENVIRONMENT.md).

## ADR-019 — SimFire/FEDS prostorna mreža, weather granica i setup gate, accepted 2026-11-03

FEDS početno stanje rasterizuje se na 256×256 ćelija od 180m u UTM projekciji,
centrirano na centroidu tačnog početnog `lf_perimeter` stanja. Početni poligon čuva
kumulativni burn scar; tačni `fireID+t` `lf_fireline` segmenti postaju burning ćelije.
FEDS ulazna nominalna rezolucija ostaje 375m i ne predstavlja se kao 180m ground truth.
Preflight koji uključuje samo početna stanja potvrđuje da svih 119 train/validation
požara stane u mrežu; eventualni neuspjeh izvatka ili fuel kodova mora se prijaviti.

gridMET se koristi kao dnevni, ex-post simulator forcing na četiri 12h segmenta kroz
48h. FEDS naive `t` pretpostavlja se UTC, a gridMET day label računa po njegovoj MST
granici; budući dnevni weather segmenti se ne daju agentu kao observation niti se
predstavljaju kao operativna prognoza. `th` NetCDF varijabla je `wind_from_direction`;
adapter je rotira za 180° radi SimFire downstream smjera. `vs` m/s i `fm100` procenti
pretvaraju se uz eksplicitan wind-adjustment faktor i procenat/razlomak konverziju.
Faktor još nije izabran i ne smije se fitovati prema svakom požaru posebno.

Uspješan one-hour Plateau smoke koristi demonstracijski vjetar/vlagu i potvrđuje samo
da SimFire v2 prima multi-cell scar/front i LANDFIRE mape. U smoke configu aktivno
trajanje ćelije je 90 update-a, što je šestostruko skaliranje 15 update-a prema omjeru
180m/30m, a ne fit prema opaženom budućem obodu. Ovo nije no-op gate.

**Posljedica:** prije PPO implementirati train-only 48h no-op replay, persistence i
zajedničku elipsnu referencu, te map-edge/area provjere. Zajedničke postavke se zaključaju
na trainu, validation se koristi samo za izbor, a 2024 test ostaje zatvoren. Ako no-op
ne nadmaši reference ili sistematski udara rub, zaustaviti agentni trening i prvo
dijagnosticirati kalibraciju ili podatke.

Evidence: [active-front audit](../../reports/real-fire-data/feds-active-front-coverage-v1.json),
[grid preflight](../../reports/real-fire-data/feds-simfire-grid-preflight-v1.json),
[gridMET archive coverage](../../reports/real-fire-data/feds-gridmet-weather-coverage-v1.json),
[one-case SimFire smoke](../../reports/real-fire-data/feds-simfire-input-smoke-v1.json),
[environment record](../research/SIMFIRE_ENVIRONMENT.md).

## ADR-020 — train-only no-op diagnostics and unselected timebase, provisional 2026-11-03

All 99 train FEDS starts now have checksum-audited LANDFIRE FBFM13 and LF2020 elevation
maps on the fixed 256×256/180m grid. A historical-weather 48h no-op runner updates
SimFire from gridMET at 12h intervals and scores cumulative burn against future FEDS
perimeters only after each segment.

A single Plateau train case is highly sensitive to wind adjustment: WAF 0.20–0.60
produces only three new cells and 61.56ha; WAF .65 produces 1,244ha by +12h, and .75–1.0
overgrow substantially and eventually touch the map edge. This is an exploratory
single-event diagnostic, not evidence about the whole cohort and not a valid setting.
No WAF is selected. A 5-minute internal step preserves the nominal 90-minute active-cell
lifetime as 18 updates; the high-spread 48h pilot on this step took about 40 seconds,
while agent decision cadence remains 12h. The 5-minute timestep is also unselected
pending train-only cohort comparison.

**Posljedica:** do not use either pilot setting for validation selection or RL. Calibrate
a small shared parameter set and choose the internal timestep using TRAIN rollouts,
compare no-op with persistence and a prespecified ellipse, then fetch validation maps
and evaluate frozen settings. Stop before PPO if the calibrated no-op misses those
baselines or exhibits map-edge artifacts. 2024 remains closed.

Evidence: [99-case train input coverage](../../reports/real-fire-data/feds-simfire-input-train-coverage-v1.json),
[single-case parameter pilot](../../reports/real-fire-data/feds-simfire-noop-pilot-v1.json),
[runner](../../scripts/run_feds_noop_episode.py),
[environment record](../research/SIMFIRE_ENVIRONMENT.md).

## ADR-021 — expose a TRAIN-only PPO execution path before benchmark calibration, accepted 2026-11-03

At the user's direct request, make it possible to run local PPO training now rather than
leave the project in another setup-only cycle. This is an execution-path decision, not
an acceptance of SimFire calibration or scientific validity. The existing no-op gate
and the unselected shared wind/timebase remain open for any benchmark, baseline, or
policy-benefit claim.

The new `FedsSimFireEnv` samples only the 99 manifest TRAIN cases, runs four 12h
decisions over 48h, and never loads future FEDS outlines for observation or reward.
Its current discrete prototype is no-op plus eight directional short fireline actions;
each line costs one budget unit, no-op stays available at zero budget, cumulative burn
is preserved, and the episode continues after budget exhaustion or fire extinction.
The CPU CLI trains a fresh MaskablePPO and stores checkpoints under ignored `.local/`.
The chosen wind factor is required explicitly and remains labeled provisional.

The bounded 64-step training smoke is only a runtime proof. Validation maps remain
unfetched, the 2024 TEST split remains closed, and this technical path does not replace
TRAIN-only no-op comparison against persistence and a predeclared ellipse.

Evidence: [environment record and command](../research/SIMFIRE_ENVIRONMENT.md),
[environment](../../src/wildfire_rl/feds_simfire_env.py),
[training CLI](../../scripts/train_feds_simfire.py),
[budget/damage tests](../../tests/test_feds_simfire_env.py).

## ADR-022 — TRAIN no-op screen fails; no shared WAF accepted, recorded 2026-11-03

Completed the paired historical-weather no-op screen over all 99 manifest TRAIN cases
for WAF `0, 0.0025, 0.01, 0.025, 0.05, 0.10, 0.20, 0.605`, with seed 0, 5-minute
internal updates, four 12-hour forcing segments, and 48-hour episodes. Each candidate
has 396 scored case-timepoints and 99/99 successful cases. The future FEDS perimeters
are loaded only after each simulator episode and used only for scoring.

The reference scores are mean IoU .5343 / mean absolute area error 2,351.7ha for
persistence and .5308 / 2,346.6ha for the fixed 2:1 ellipse. The best candidate mean
IoU is .4769 (WAF .0025); the lowest candidate area error is 2,262.1ha (WAF .01). High
WAF values create map-edge artifacts; low WAF values avoid the edge but remain materially
below both references on IoU. **No candidate satisfies the screen** (complete cohort,
zero edge contacts, and better mean IoU plus lower area error than both references). No
WAF or internal timestep is accepted.

**Consequence:** technical PPO smoke remains possible, but benchmark/policy-benefit
training is blocked. Diagnose shared forcing, rasterization, and SimFire response; then
repeat the unchanged TRAIN gate with an explicitly documented candidate set. Do not
fetch validation maps until a TRAIN candidate passes and settings are frozen; keep 2024
TEST closed. This is a TRAIN-only model screen, not physical validation because FEDS
perimeters are satellite-derived estimates and gridMET values are coarse proxies.

A follow-up sensitivity run at WAF .01 with a 1-minute internal step also completed
99/99 cases with no edge contact and mean IoU .4771, effectively unchanged from .4769
at 5 minutes. The supported 3/10/15-minute steps were not run; no timebase is selected.

Evidence: [cohort screen report](../../reports/real-fire-data/feds-simfire-train-noop-screen-v1.json),
[environment record](../research/SIMFIRE_ENVIRONMENT.md),
[TRAIN evaluator](../../scripts/evaluate_feds_train_noop.py).

## ADR-023 — diagnosed no-op deficit and preregistered spread-threshold candidates, accepted 2026-11-04

Under the user's overnight mandate (2026-11-03: work through roadmap steps 5–8 without
questions; if the gate fails again, continue clearly labelled as exploratory), the
TRAIN inputs were rebuilt on a second machine. All 99 LANDFIRE fuel/elevation/start-mask
hashes and all nine gridMET archive hashes equal the committed reports, and the WAF .01
cohort rerun reproduces ADR-022 exactly (mean IoU .476852, area error 2,262.1ha).

[Diagnosis](../../reports/real-fire-data/feds-simfire-train-noop-diagnosis-v1.json):
the entire mean-IoU deficit sits in the third of timepoints where FEDS barely grows
(observed/initial ≤1.36). There SimFire adds ~262 cells against ~59 observed, with 2.9%
precision. In the fastest-growing third SimFire already beats persistence (+.035).
Even at WAF .01 SimFire grows in 63% of timepoints regardless of observed growth. The
failure is discrimination of *which* fires grow, not heading. Many static FEDS fires were
probably contained or suppressed, which a free-burning no-op cannot represent.

SimFire ignites a neighbour only when accumulated spread exceeds the 180 m cell within
the active-cell lifetime (90 min), i.e. R ≥ ~6.6 ft/min. A shared rate-of-spread
multiplier below one therefore acts as a spread threshold: weak no-wind/slope spread
stops, while windier or drier segments still grow. The preregistered set, fixed before
any run, is the 3×3 grid `ros_multiplier ∈ {0.35, 0.5, 0.7}` × `WAF ∈ {0.05, 0.2,
0.4}`, with lifetime 90 min, 5-min internal step and seed 0, scored with the unchanged
strict rule and unchanged persistence/ellipse references.

**Selection rule:** if any candidate passes, freeze the passing candidate with the highest
mean IoU (tie: lower area error). If none passes, freeze the zero-edge candidate with the
highest mean IoU among these nine plus the reproduced WAF .01/ROS 1.0 run, labelled
`gate_status: FAIL_exploratory`; steps 6–8 then proceed as exploratory only. Validation
is scored once with the frozen record and is not used for re-selection. 2024 TEST stays
closed.

Evidence: [diagnosis tool](../../scripts/diagnose_feds_noop_gate.py),
[shared setup](../../src/wildfire_rl/feds_simfire_setup.py),
[evaluator](../../scripts/evaluate_feds_train_noop.py).

## ADR-024 — gate result frozen as FAIL; separate free-burn stress scenario for steps 7–8, accepted 2026-11-04

None of the nine ADR-023 candidates passed. The best zero-edge candidate, ROS 0.35 /
WAF 0.05, reaches mean IoU .5266 and area error 2,350.5ha against persistence .5343 /
2,351.7ha and the ellipse .5308 / 2,346.6ha. By the preregistered rule it is frozen in
[the gate freeze record](../../configs/frozen/feds-simfire-gate-freeze-v1.json) as
`FAIL_exploratory`. Higher WAF or ROS created map-edge contacts and lower IoU.

That frozen setting approaches persistence by suppressing spread: on TRAIN the median
fire adds 0 cells in 48h, only 30/99 fires grow at all and 2/99 add ≥50 cells. A fireline
benchmark on it cannot discriminate policies, because there is almost nothing to stop.
The gate itself is structurally biased toward persistence: many FEDS fires were
evidently contained, while a no-op simulator burns freely.

So steps 7–8 use a second, separately labelled **free-burn stress scenario**, chosen from
no-op statistics only and before any policy run: the zero-edge TRAIN candidate with the
lowest mean absolute area error across ADR-022/023 and the reproduction, i.e. WAF .01 /
ROS 1.0 / 90-min lifetime / 5-min step (2,262.1ha, below both references; IoU .4769,
below both). [Stress record](../../configs/frozen/feds-simfire-stress-scenario-v1.json),
`gate_status: FAIL_stress_scenario`. Results on it are simulator policy comparisons, not
calibrated or physically validated suppression effects.

Both records are scored once on VALIDATION no-op and are not re-selected afterwards. Note
for the audit trail: the validation LANDFIRE fetch was started about one minute before the
gate freeze commit; no validation case was simulated or scored before either record was
committed. 2024 TEST remains closed.

**Consequence / recommendation for the team (not adopted here):** consider a growth-aware
gate (e.g. scored only on fires that FEDS shows growing, or with a containment model)
before treating any no-op setting as calibrated.

## ADR-025 — step-7 intervention unit, matched heuristics and paired benchmark, accepted 2026-11-04

**Budget unit.** One unit is one 20-person handcrew shift. It builds one straight fireline
segment of seven 180 m cells: about 1.26 km on an axis, up to about 1.8 km diagonally.
NWCG sustained production tables for 20-person crews list roughly 2–15 chains/h
(about 40–300 m/h) depending on fuel and crew type, i.e. about 0.3–2.4 km per 8h shift
([NWCG Firefighter Math 9.8 / PMS 410-1 Appendix A](https://www.nwcg.gov/course/ffm/math-terms-and-statistics/98-production-rates),
consulted 2026-11-04 through search excerpts; the tables are based on pre-1980 sources
and real rates vary widely). The segment length sits inside that range. Line is placed
instantly at the 12h decision; travel time, build-over-time, holding, burnout and line
failure are not modelled. This simplifies TASK-020 (16 sectors, crew-hours over time).
That remains future work.

**Action and placement.** Discrete(9): no-op or one of eight sectors. The new
`front_edge` placement anchors the segment two cells (360 m) beyond the active-front cell
that leads in the chosen sector, perpendicular to it. Only unburned cells receive line.
The older centroid placement is kept for the earlier smoke. Budgets per 48h episode are
0, 1, 2 and 4; at most one line per 12h decision; no-op always legal; the episode always
runs four decisions. Damage is SimFire cumulative burned area added after the FEDS start;
the reward is its negative (cells/100). Future FEDS outlines are never used.

**Matched heuristics** decide from the same observation dictionary and action mask as
PPO, never the full-resolution map: no-op, uniformly random legal line, downwind (current
12h wind-to heading) and advancing-front (pooled burned-area centroid → active-front
centroid). Each spends a unit at the first legal opportunity.

**Benchmark** ([script](../../scripts/benchmark_feds_policies.py)): every policy runs on the
same scenarios, budgets, horizon, simulator record and seed, paired by scenario. At B=0
every policy must reproduce no-op exactly (determinism check). VALIDATION requires a
TRAIN freeze record. A smoke on seven TRAIN cases passed the B=0 check.

## ADR-026 — step-8 budget-adaptation protocol, accepted 2026-11-04 (before any policy result)

Simulator: the ADR-024 free-burn stress record only. Training uses the 99 TRAIN cases;
evaluation uses the 20 VALIDATION cases once; TEST stays closed.

- **Base ("pretrained") policy:** MaskablePPO from scratch at reference budget B=2, 8,064
  decisions (7 parallel envs × 16-step rollouts, batch 56, 4 epochs, γ=1, lr 3e-4,
  entropy 0.01, MLP 64×64, observation budget scale fixed at 4).
- **Adaptation:** each base is fine-tuned for 3,024 decisions at B=1 and at B=4. The
  **matched control** is the same-length fine-tune at B=2, which separates "more training"
  from "budget-specific adaptation".
- **Seeds:** 11, 12 and 13 in the first round. Measured throughput (16.7 min per base) leaves
  room for seeds 14 and 15; they are added now, before any evaluation, and run
  unconditionally if time allows. The report states how many seeds finished.
- **Evaluation:** paired by VALIDATION scenario at B ∈ {0,1,2,4} for no-op, the ADR-025
  heuristics, every frozen base and every fine-tune (deterministic actions). Primary
  contrasts: fine-tuned-at-B minus frozen base at B, and fine-tuned-at-B minus matched
  control at B, for B ∈ {1,4}. Seed-averaged scenario bootstrap 95% intervals; per-seed means
  reported too. B=0 must reproduce no-op exactly.
- Compute: local CPU only, about 6–8k decisions/h per process group. This is a small,
  underpowered study; null or negative results are reported as such.

## ADR-027 — step-8 result: base PPO helps, budget fine-tuning shows no gain, recorded 2026-11-04

The ADR-026 protocol ran to completion: five seeds (11–15), each with a base PPO at B=2
(8,064 decisions) and three 3,024-decision fine-tunes (B=1, B=4, matched control B=2),
for 20 policies. With no-op and the three ADR-025 heuristics, that is 24 policies × 20
VALIDATION fires × 4 budgets = 1,920 paired episodes, with no errors. At B=0 every policy
equals no-op; the 1,280 episodes shared with an earlier three-seed pass are bit-identical.

On the free-burn stress scenario, no-op adds 324.3ha per fire on average. Seed-averaged
deltas (scenario bootstrap 95% CI):

| Contrast | B=1 | B=2 | B=4 |
|---|---|---|---|
| frozen base − no-op | −5.1 [−10.9, −0.4] | −16.6 [−35.4, −3.7] | −19.7 [−42.0, −4.1] |
| fine-tuned − frozen base | −0.4 [−1.2, 0.4] | +1.3 [−3.0, 6.8] (control) | +0.6 [−1.5, 2.3] |
| fine-tuned − matched control | +0.9 [−1.3, 3.6] | — | −1.6 [−8.7, 4.1] |
| downwind heuristic − no-op | −9.1 [−21.7, 0.0] | −28.0 [−69.7, −0.2] | −28.0 [−69.7, −0.2] |

**Reading:** a learned policy beats doing nothing in this simulator, but budget-specific
fine-tuning gives no measurable benefit over the frozen base or over equal extra training.
A simple downwind rule is at least as good as PPO. Per-seed results differ widely, and
several seeds converge on downwind-like behaviour. Most simulated fires stop within 12h
(90-min active cells), so extra budget rarely finds a legal placement. That, the
single-segment action and 20 scenarios bound this null result. It is a simulator
finding, not evidence about real suppression.

Evidence: [benchmark summary and training receipts](../../reports/real-fire-data/feds-simfire-policy-benchmark-v1.json),
[figure](../../reports/real-fire-data/feds-simfire-policy-benchmark-v1.png),
[analysis](../../scripts/analyze_budget_adaptation.py).

### ADR-027 addendum — seed-level intervals, recorded 2026-11-04

The ADR-027 table intervals resample scenarios after averaging seeds, so they omit
seed-to-seed variation, which dominates here. Recomputed on the same 1,920 episodes
(no new simulation), with a two-level bootstrap over seeds then scenarios (95%):

| Contrast | B=1 | B=2 | B=4 |
|---|---|---|---|
| frozen base − no-op | −5.1 [−13.2, +0.5] | −16.6 [−43.0, −2.8] | −19.7 [−46.7, −3.1] |
| fine-tuned − frozen base | −0.4 [−5.4, +3.8] | +1.3 [−17.9, +20.9] (control) | +0.6 [−14.5, +15.6] |
| fine-tuned − matched control | +0.9 [−4.8, +8.3] | — | −1.6 [−17.8, +15.2] |

Corrected reading: the base policy's benefit over no-op holds at B=2 and B=4 and is
marginal at B=1. Budget fine-tuning shows no measurable gain, but with five seeds effects
of roughly ±12–20ha at B=2/4 cannot be excluded. These intervals, and the per-seed t-intervals in the
[summary](../../reports/real-fire-data/feds-simfire-policy-benchmark-v1.json), are the ones to quote.

In-sample supplement (same day, after the VALIDATION result, TRAIN only): on all 99 TRAIN
fires (9,504 episodes) the frozen base again beats no-op (−35.9/−71.3/−99.8ha at B=1/2/4
against 1,343.6ha). Fine-tuning again shows no gain (two-level CIs span zero), and downwind
is at least as good. Budget fine-tuning does not help even on the fires it was trained on,
so the null is not an overfitting artefact. It points to a weak budget signal in this action
and simulator design.

### ADR-024 addendum — verbatim approval and validation-use rule, recorded 2026-11-04

The user's words in the session, verbatim (2026-11-03, about 23:50 CET):

- Request: "da do 6 ujutro pokusas uraditi do (i ukljucujuci) 8. zadatka da li mislis da
  bi to mogao da uradis, koristeci internet resurse, lokalne resurse koje imas, i
  pokusavajuci da napredujes ka tome da uradis to najbolje sto mozes" and "da mene ne
  pitas nista jer necu biti tu da odgovorim".
- The option proposed to them, including the starred defaults: "Ako gate ponovo padne: ★
  nastavljam korake 6–8 sa najboljim TRAIN kandidatom, jasno označeno kao *eksploratorno,
  gate FAIL*." Downloads: "★ dozvoljeni validation LANDFIRE/FEDS rasteri, ako gate prođe ili
  po tački 1".
- Reply: "potvrdjujem sve sto si rekao".

**Validation-use rule:** every VALIDATION result was produced after the TRAIN gate failed
and was **not** used to choose candidates, tune parameters, or decide that the gate
passes. The stress record was chosen from TRAIN no-op statistics before any validation
scoring. If a later TASK-019 fix makes the TRAIN gate pass, rerun the gate on TRAIN first,
then validation, and mark the exploratory step 6–8 results superseded.

## ADR-028 — synthetic CA training with physically bounded units; real FEDS cases only for the final test, accepted 2026-11-04

The user asked on 2026-11-04 to stop training on real cases and to train and validate
on synthetic fires whose spread probability depends on cell fuel type. Units must obey
real-world limits: finite count, no teleporting, bounded line production. Human life
has priority. Real cases are kept for testing the trained agent. The previous path
(ADR-021–027) trained on real FEDS cases in an uncalibrated SimFire and placed line
instantly in 12h steps, so its policy results cannot support a transfer claim.

Decision:
- **Simulator.** A new numpy CA ([spec](../research/SYNTHETIC_CA_ENV.md)) on 180 m
  FBFM13 grids. Per-pair contact rates come from Anderson (1982) ROS with a
  Rothermel-style wind term and an Alexandridis-style slope term. A contact calibration
  makes the emergent head rate on flat line fires match the table within about 15%.
  It is a training simulator, not a validated fire model.
- **Data roles.** Training uses procedurally generated landscapes, weather and ignitions
  (seed ≥ 1,000,000). In-training validation uses fixed seeds 0–255. The 119 local FEDS
  cases (99 ex-TRAIN, 20 ex-VALIDATION, reported separately) are touched only by the
  final test of locked policies, plus a calibration-gap diagnostic (no-op versus FEDS
  growth) that is reported but never used as a gate. TEST 2024 stays closed.
- **Units.** 20-person hand crews and dozers. Line rates come from PMS 410-1 App. A,
  travel speeds from Sullivan et al. 2020 or stated assumptions. Units arrive over time
  2–4 km from the fire, cannot enter burning cells or water, retreat automatically
  when fire is within two cells, and are lost if their cell ignites.
- **Reward.** The user's intent ("reward lower fire growth, penalise same or higher")
  is implemented counterfactually. `r_t = (D_noop,t − D_agent,t) / max(W_noop, 20) −
  1.0 × units lost`. D is weighted new damage (vegetation 1, urban 91 = 50), and the
  no-op rollout uses common random numbers. The episode return is the fraction of no-op
  damage saved. Both rollouts continue 12h past the horizon with lines held, so merely
  delaying the fire earns nothing. A literal growth-trend reward would telescope and
  pay for natural burnout; it is not used.
- **Headroom gate before PPO (preregistered here).** On synthetic validation seeds
  0–127 (full curriculum), the best scripted tactic must reach a mean saved fraction
  ≥ 0.05, with a paired bootstrap 95% CI for (best − random) above 0. If this fails, unit
  or simulator settings change first, not the RL setup.
- **PPO acceptance (preregistered here).** A checkpoint is chosen only by synthetic
  validation. It counts as learned if, on validation seeds 0–255, its mean return beats
  the best scripted tactic with a paired 95% CI above 0 and it loses no more units than
  that tactic. The real-case test is then run once per locked checkpoint.

Consequences: results are simulator-only. The calibration gap to FEDS growth bounds any
real-world reading. The old SimFire/FEDS path remains historical and unchanged.

### ADR-028 addendum — headroom gate history, recorded 2026-11-04

All runs use synthetic validation seeds 0–127 on the full curriculum, scored as the
paired saved fraction against the random policy.

| Version | Environment change | Best tactic, mean saved | CI (best − random) | Units lost (best) |
|---|---|---|---|---|
| v1 | as accepted | direct flank 0.058 | [0.026, 0.086] | 16 |
| v2 | resample fires whose no-op adds < 30 cells (the v1 median was 15 cells) | 0.117 | — | 33 |
| v3 | BFS escape at 4 cells | 0.029 | — | 31 |
| v4 | overrun with an open neighbour = close call (−0.1, displaced); surrounded = loss (−1.0); escape at 2 cells | **0.116** | **[0.069, 0.135]** | **0** |

v1 passed narrowly, but half of its episodes carried no signal. v2 to v4 change the
environment, not the gate. The 180 m cell is far wider than the tabled flame length (at
most ~6 m, Anderson 1982), so working next to the fire edge is realistic. Only being
surrounded is treated as an entrapment. **Gate: PASS on v4.** PPO training uses v4.

### ADR-028 addendum — validation bar, stop rule and selection bias, recorded 2026-11-04 (main-1 at 200k steps)

- **Comparable bar.** The training callback validates on seeds 0–63 with the full
  curriculum on the current environment, which includes the per-variant staging key.
  The heuristics measured on the same seeds and environment:

  | Policy | Mean saved | Mean return |
  |---|---|---|
  | direct_flank | 0.087 | **0.062** |
  | protect_urban | 0.062 | 0.045 |
  | downwind_indirect | 0.040 | 0.030 |
  | random | 0.010 | −0.007 |
  | no-op | 0 | −0.017 |

  The v4 headroom figure of 0.116 used seeds 0–127 before the staging change and is not
  this bar.
- **Stop rule for main-1 (written before the 300k result).** Stage B starts at 450k, so
  judge only from 600k onward. If three consecutive validations bring no new best and the
  best validation return is still below direct_flank's 0.062, stop main-1 and switch to
  plan B. Plan B is a behaviour-cloning warm start: copy direct_flank (plus
  protect_urban) actions on training seeds ≥ 1M only, then MaskablePPO fine-tuning with
  the same environment and reward. Documentation must then say that the policy starts
  from the scripted tactic.
- **Selection bias.** The best checkpoint is chosen on seeds 0–63, while acceptance runs
  on 0–255, which contains them. Acceptance stays as preregistered, and 64–255 is also
  reported as the selection-free result.

### ADR-028 addendum — main-1 result: FAIL against the best heuristic, recorded 2026-11-05

The main-1 run used MaskablePPO with 1.5M steps (stage A to 450k, then B), 6 environments,
fire reuse ×4 and about 4.3h of compute. Validation return on seeds 0–63 went 0.037
(100k), 0.024 (400k), 0.038 (800k), 0.044 (1.1M), **0.058 (1.2M, best)** and 0.035
(1.5M). The stop rule never triggered, because a new best kept arriving.

A diagnosis at 400k showed the policy built more line than direct_flank (613 versus 242
cells on 12 seeds), but with a median distance to the fire of 14 cells against 3. Most
of its line was therefore too far away to matter within the horizon, which is a
credit-assignment failure.

Acceptance (preregistered) on seeds 0–255, best checkpoint, deterministic:

| Policy | Mean return | Mean saved | Units lost |
|---|---|---|---|
| direct_flank | **0.088** | 0.123 | 0 |
| protect_urban | 0.062 | 0.088 | 0 |
| PPO main-1 | 0.047 | 0.052 | 0 |
| downwind_indirect | 0.031 | 0.051 | 1 |
| random | 0.010 | 0.020 | 1 |
| no-op | −0.010 | 0 | 2 |

PPO − direct_flank = −0.042, 95% CI [−0.071, −0.012]. On the selection-free seeds 64–255
it is −0.054, CI [−0.091, −0.019]. **FAIL.** The learned policy beats random and
downwind_indirect and loses no units, but it is worse than the simple flank rule. Per
the stop-rule addendum the next step is plan B: a behaviour-cloning warm start from
direct_flank, the best tactic, on training seeds ≥ 500M only, then PPO fine-tuning.
Evidence: [acceptance report](../../reports/synthetic/acceptance-main1-best.json),
[validation curve](../../reports/synthetic/main-1-validation.jsonl).

### ADR-028 addendum — plan B: BC warm start and fine-tuning, recorded 2026-11-05 (before fine-tune results)

- **bc-2.** Behaviour cloning of direct_flank, initialised from main-1 final weights. 40
  rounds × 42 episodes on training seeds ≥ 500M; each fit uses the last 3 rounds, 8
  epochs, lr 1e-3. Agreement with the teacher on slots that had a real choice reached
  about 95–96%. A first attempt (bc-1) took too few gradient steps and was stopped at 41%.
- **bc-2 on validation seeds 0–63:** return 0.093 (saved 0.115, 0 units lost), against
  direct_flank's 0.062. The clone outperforms its teacher on these seeds.
- **ft-1.** MaskablePPO fine-tuning from bc-2, stage B only, 600k steps, lr 1e-4, entropy
  0.001, clip 0.1.
- **Candidate selection.** The candidates are bc-2 itself and every ft-1 validation
  checkpoint. The one with the highest return on seeds 0–63 is locked and goes through the
  preregistered acceptance on 0–255, with 64–255 reported as the selection-free result.
- **Reporting.** Documentation must say the policy starts from the scripted tactic.

### ADR-028 addendum — policy-v1 locked; acceptance FAIL (tie with direct_flank), recorded 2026-11-05

The ft-1 validation return on seeds 0–63 was 0.086, **0.109** (200k), 0.088, 0.087, 0.065
and 0.101 (600k). The 200k checkpoint beats bc-2 (0.093) and is locked as
`policy-v1` (sha256 `701ccce2…6ad9`, [hash file](../../reports/synthetic/policy-v1.sha256)).

Acceptance on seeds 0–255 (paired, deterministic):

| Policy | Return | Saved | Units lost | Close calls |
|---|---|---|---|---|
| policy-v1 | **0.091** | 0.122 | 1 | 70 |
| bc-2 | 0.090 | 0.118 | 0 | 72 |
| direct_flank | 0.088 | 0.123 | 0 | 90 |
| protect_urban | 0.062 | 0.088 | 0 | 66 |
| downwind_indirect | 0.031 | 0.051 | 1 | 42 |
| random | 0.010 | 0.020 | 1 | 14 |
| no-op | −0.010 | 0 | 2 | 5 |

- **Against direct_flank:** policy-v1 − direct_flank = +0.003, CI [−0.026, +0.032],
  wins 102 and losses 111. On selection-free seeds 64–255 it is −0.012, CI [−0.047,
  +0.021]. Policy-v1 also loses one unit more. **FAIL**: the learned policy is
  statistically tied with its teacher. The 0.109 measured on 0–63 was inflated by
  selection.
- **Against no-op:** +0.101, CI [0.075, 0.129], wins 162 and losses 38. The agent clearly
  reduces simulated damage relative to doing nothing.
- **Next step.** Per ADR-028 the locked checkpoint is now tested once on the 119 real
  cases, and the calibration-gap diagnostic is run. The real cases did not influence any
  training, selection or simulator setting up to this point.

Evidence: [acceptance report](../../reports/synthetic/acceptance-policy-v1.json),
[ft-1 validation](../../reports/synthetic/ft-1-validation.jsonl).

### ADR-028 addendum — one-time real-case test and calibration gap, recorded 2026-11-05

Locked checkpoints (policy-v1, plus bc-2 and main-1 best for reference) were tested once
on the 119 local FEDS cases. Each case uses its real LANDFIRE fuel and terrain, gridMET
weather and initial FEDS perimeter. The CA computes the outcome, with 48h + 12h tail and
the same units for every policy: 2 dozers and 2 hand crews arriving at 30–120 min.

| Contrast (all 119) | Saved fraction | Return |
|---|---|---|
| policy-v1 − no-op | **+0.120** [0.089, 0.154], wins 100 / losses 2 | +0.076 [0.040, 0.115] |
| policy-v1 − direct_flank | +0.002 [−0.026, 0.031] | **+0.048** [0.012, 0.084] |
| policy-v1 − protect_urban | +0.034 [0.008, 0.062] | +0.052 [0.015, 0.088] |

- **Groups.** Ex-train (99) and ex-validation (20) point the same way. The 20-case
  intervals are wide.
- **Return.** The return advantage over direct_flank comes from safety: 53 close calls
  against 107, with no units lost by either. The saved area is the same.
- **Totals.** Urban cells burned: no-op 1,623, direct_flank 1,543, policy-v1 1,513.
  Saved area: policy-v1 about 56,000 ha, direct_flank about 60,000 ha.
- **Caveats.** In 34 of 119 cases the no-op fire reaches the crop edge, and 4 cases have
  initial cells outside the crop.

Calibration gap: the no-op CA compared with the observed FEDS perimeters. This is a
diagnostic only, never a gate, and it was run after locking.

| Hour | Median sim/obs area (ex-train / ex-val) | Median IoU | Sim grows more |
|---|---|---|---|
| 12 | 1.29 / 1.00 | 0.52 / 0.58 | 67% / 50% |
| 24 | 1.25 / 1.11 | 0.35 / 0.38 | 66% / 60% |
| 48 | 1.60 / 1.24 | 0.27 / 0.30 | 65% / 65% |

The simulator overgrows the typical real fire, which is expected for unsuppressed spread
against suppressed reality. It undergrows about a third of the cases.

**Reading.** In the CA, on real landscapes, weather and ignitions it never trained on,
the agent trained only on synthetic fires keeps its synthetic behaviour. It clearly
beats doing nothing and matches the best scripted tactic in saved area with fewer
close calls. It did not pass the preregistered synthetic acceptance against
direct_flank. The outcomes are simulated, the simulator is uncalibrated (median IoU
0.27–0.30 at 48h), and nothing here is evidence about real suppression.
Evidence: [real-case test](../../reports/synthetic/real-cases-test-v1.json),
[calibration gap](../../reports/synthetic/calibration-gap-v1.json).

### ADR-028 addendum — real-case exposure and edge sensitivity, recorded 2026-11-05

- **Exposure before locking.** Before policy-v1 was locked, all 119 real cases were
  loaded for shape, fuel-code and crop checks. One train case (plateau) was smoke-run
  through the gap diagnostic (no-op only) to test the script. No simulator, reward,
  training or selection setting was changed after that.
- **Edge sensitivity.** The test was recomputed from the same report on the 85 cases
  where the no-op fire never reaches the crop edge and no initial cells lie outside the
  crop:

  | Contrast (85 cases) | Saved fraction | Return |
  |---|---|---|
  | policy-v1 − no-op | +0.149 [0.110, 0.193], wins 67 / losses 2 | +0.119 [0.078, 0.165] |
  | policy-v1 − direct_flank | +0.017 [−0.019, 0.054] | +0.044 [0.000, 0.087] |

  - Close calls: 26 against 49. Units lost: 0 against 0.
  - Saved area: 35,400 ha against 32,900 ha, out of 223,200 ha of no-op damage.
- **Conclusion.** The headline holds without the edge cases.

## ADR-029 — results of ADR-022 to ADR-028 invalid pending rerun; remediation plan, recorded 2026-11-09

A review of PRs #3–#5 (2026-11-09) found a data bug that affects every SimFire and CA
result built on real FEDS starts. This ADR supersedes the *results* of ADR-022 through
ADR-028 (including all ADR-028 addenda). Their protocols, code and preregistrations stay
as history; their numbers must not be cited as findings until rerun.

**The bug (fixed).** `scripts/sample_gridmet_episode_weather.py` cached the nearest gridMET
cell per (year, variable) and reused the first case's cell for every later case of that
year. The committed-era weather file had one cell per year: 97/99 TRAIN and 19/20
VALIDATION episodes got weather from another fire (median 782 km, max 1,774 km away). The
fix (commit e18a265, merged with PR #3) selects the cell per case, records its distance and
refuses cells beyond 5 km; a local regeneration gives 118 distinct cells for 119 cases
(two FPA records share one FEDS fire) and a maximum distance of 2.8 km. The old ignored
`.local/gridmet/feds-episode-weather-v1.json` (sha256 `7b0aa405…`) is the defective file.

**What this invalidates.**
- ADR-022 and ADR-023/024: SimFire gate numbers for all WAF/ROS candidates and the ellipse
  reference (its heading uses the first-segment wind). Persistence numbers are unaffected.
- ADR-024 validation scoring, ADR-025–027 benchmark and budget study: comparisons remain
  internally paired, but the inputs are not the fires' historical weather.
- ADR-028 real-case test and calibration gap (116/119 cases had foreign weather).

**Other confirmed defects** (each gets its own fix PR before any rerun):
1. Metrics: IoU includes the shared initial burn (growth-only IoU is ~0.1, not 0.27–0.5);
   the "downwind" ellipse is symmetric about the front centroid.
2. SimFire environment: diagonal lines touch only at corners (4 of 6 links) and SimFire
   spreads 8-connected, so fire leaks through; line strength depends on the internal step
   (fixed ROS attenuation after `R *= update_rate`); the policy observes the exact
   weather of the next 12h; the VALIDATION freeze guard exists only in CLI scripts; the
   two-level bootstrap/t-interval have no tests; some line episodes burn more than no-op.
3. Benchmark reading: base PPO is not distinguishable from a random legal line
   (B=2: −15.1 ha, 95% CI [−41.1, 1.8]); the downwind −28 ha rests on 4/20 fires.
4. Synthetic CA: build progress resets whenever the action changes, even in the same cell;
   line cells inside the no-op footprint count as saved; real-case return is dominated
   by the close-call penalty, so "+0.048 return vs direct_flank" is a safety-standoff
   difference, not better suppression.
5. CI installs no NumPy, so 14–18 numeric tests skip; green CI does not cover them.

**Decision.** Merge PRs #3–#5 as history (merge commits, branches kept) with this notice,
then fix in separate PRs (TASK-021–024), record the open choices in a new ADR before any
rerun (TASK-025), and only then rerun (TASK-026). No result may be cited from ADR-022–028
until TASK-026 replaces it. TEST 2024 stays closed. Plan and acceptance:
[NEXT_SESSION](../NEXT_SESSION.md), [BACKLOG](../BACKLOG.md).

## ADR-030 — rerun decisions: observation, line strength, growth-aware gate, statistics, staged rerun, accepted 2026-11-09

Closes TASK-025 from ADR-029. Accepted by the user (Harun) on 2026-11-09 from the options
proposed after the PR #3–#5 review. Fixed before any rerun; nothing below was chosen after
seeing a new result. Supersedes the corresponding parts of ADR-019 (weather visibility),
ADR-022/023 (gate rule and references) and ADR-026 (seed count and contrasts).

**1. Weather in the observation.** Policies and heuristics observe the forcing of the
*previous* 12h segment; at decision 0 they observe the initial conditions. The upcoming
segment's forcing is never observed. A perfect-forecast variant may be run later only as
a labelled ablation.

**2. Line strength and internal step.** The fireline rate-of-spread attenuation is scaled
with the internal update interval (implemented in our wrapper, not by patching SimFire), and
the internal step is fixed at 5 minutes for every SimFire experiment. A test must show the
same fire and line give the same outcome at 1 and 5 minutes within tolerance.

**3. Growth-aware no-op gate (replaces the ADR-022/023 strict rule).**
- *Metric.* Growth-only IoU: cells outside the initial FEDS mask, as implemented in TASK-022.
  Persistence has growth IoU 0 by construction, so the reference is the downwind 2:1 ellipse
  (initial fire at the rear focus, 180 m per 12h head advance), as implemented in TASK-022.
- *Strata, outcome-blind to SimFire.* A TRAIN case is *growing* when its observed FEDS
  burned area at +48h is at least 1.10 × its initial area (same 180 m rasterization);
  otherwise *non-growing*.
- *Pass rule.* All TRAIN cases complete without errors; zero SimFire map-edge contacts in
  any case; on growing cases, SimFire mean growth IoU over the four timepoints is higher
  than the ellipse's.
- *Non-growing cases* are reported separately (overgrowth in ha and cells) as the known
  limitation of a free-burning no-op against contained fires; they do not decide the gate.
- *Candidates, fixed now.* The ADR-022 WAF list {0, .0025, .01, .025, .05, .10, .20, .605}
  at ROS multiplier 1.0, plus the ADR-023 grid ROS {0.35, 0.5, 0.7} × WAF {0.05, 0.2, 0.4};
  active-cell lifetime 90 min, 5-min step, seed 0.
- *Selection.* If any candidate passes, freeze the passing candidate with the highest
  growing-case growth IoU (tie: lower mean absolute area error). If none passes, record
  FAIL, freeze nothing, and stop before stage 2 for a user decision.
- VALIDATION is scored once with the frozen record and never used for selection; TEST 2024
  stays closed.

**4. Benchmark statistics (replaces the ADR-026 plan).**
- 10 seeds per trained configuration.
- Primary contrasts: base PPO − random legal line and base PPO − best heuristic, at
  B = 1, 2, 4 (six tests). The best heuristic is the one with the largest mean reduction
  versus no-op at B = 2 on TRAIN; it is chosen before any VALIDATION run.
- Inference: paired by scenario on seed-averaged deltas; exact sign-flip test, Holm
  correction across the six primary tests at α = .05; two-level (seed × scenario) bootstrap
  95% CIs. Every contrast also reports the number of scenarios that changed and the result
  without the largest scenario. Contrasts against no-op are reported as sanity checks only.
- Budget fine-tuning contrasts (fine-tuned − frozen base, fine-tuned − matched control)
  follow the same inference and are secondary.

**5. Synthetic CA evaluation.** The training reward keeps its safety penalties. For
acceptance, the primary outcome is saved fraction with the TASK-024 line-credit rule (a
line cell that burns under no-op is not saved). Safety is a non-inferiority condition: the
policy may not have more close calls or more lost units than the comparator heuristic.
Return is reported but does not decide acceptance.

**6. Cohort duplicate.** FPA records `fpa-fod-400305302-sugar-pine` and
`fpa-fod-400389825-columbus` join the same FEDS fire (fireID 58826, same start). Rule: keep
one record per FEDS fire, the one with the lower FPA `fod_id` (sugar-pine), giving 98 TRAIN
cases. The manifest change and its new hash land in stage 1, before the weather
regeneration.

**7. Staged rerun (TASK-026); each stage needs the user's explicit go-ahead.**
1. *Stage 1 — no training.* Prerequisites: TASK-021–024 merged; FEDS timestamp timezone
   checked (TASK-027); duplicate removed. Then regenerate gridMET with the fixed sampler and
   record its hash in the reports, run the gate above on TRAIN, freeze, score VALIDATION once.
2. *Stage 2 — SimFire benchmark and budget study* with the frozen record, 10 seeds, the
   ADR-030 statistics plan. Only if stage 1 passes, or the user labels it exploratory.
3. *Stage 3 — synthetic CA retraining and locking*, then the one-time real-case test and
   calibration with growth metrics. Only after the user decides which simulator is primary
   for the poster, informed by stages 1–2.

Context: ADR-029 above; plan and status in [NEXT_SESSION](../NEXT_SESSION.md).

### ADR-030 addendum — line charge stays in the training reward, accepted 2026-11-09

Raised by the TASK-024 fix (PR #11). A line cell that the paired no-op fire burns is
charged as agent damage (it is consumed, not saved). The user decided that this charge is
part of the **training reward**, not only of evaluation: training and evaluation use one
damage rule, and an evaluation-only charge would keep rewarding line placed on cells that
burn anyway, which is the bias ADR-029 removed. The safety penalty weights (1.0 per lost
unit, 0.1 per close call) are unchanged.

The charge is applied in the decision where the line cell appears inside the no-op
footprint, not when the no-op fire would reach it. Undiscounted totals, and therefore all
evaluation numbers, are identical; under PPO discounting early line inside the footprint
pays a small extra cost. This is accepted as is and recorded here; charging at the no-op
burn time would need a per-cell burn index and is not planned.

### ADR-030 addendum — gate reference and case score made exact, recorded 2026-11-09

The review of PR #9 (TASK-022) found that the ADR-030 §3 text could not be computed as
written. These clarifications were fixed before any gate run on the corrected weather or the
new metrics; no result exists that could have informed them.
- **Ellipse size.** "180 m per 12h" is the semi-major axis growth, as in ADR-022. With the
  ignition point at the rear focus the head reaches about 336 m per 12h downwind and the back
  about 24 m upwind. (Read as a 180 m head advance, the 12h ellipse would be under one cell
  wide.)
- **Ignition point.** The leading edge of the initial active front along the heading (mean of
  the front cells within half a cell of the most downwind one), not the front centroid, which
  can lie inside the scar so that the ellipse adds no cell. This makes the reference stronger,
  not weaker. The report counts cases where the ellipse still adds no cell.
- **Case score.** A case's growth IoU is pooled over its four timepoints (sum of overlaps /
  sum of unions). A plain mean over timepoints is undefined when neither mask has grown yet,
  and dropping undefined timepoints per method would unpair SimFire and the ellipse. Persistence
  scores 0 on every growing case. The gate statistic is the mean case growth IoU over growing
  cases.
- The ADR-022/023 `strict_screen` stays in reports for comparison only and is marked as
  superseded by `growth_gate`.

### ADR-030 addendum — synthetic CA comparator and the real-case test, recorded 2026-11-09

From the review of PR #11 (TASK-024), fixed before any rerun of locked or new policies.
- **Comparator.** "The comparator heuristic" in §5 is the scripted heuristic with the highest
  mean saved fraction on the synthetic acceptance seeds. Safety non-inferiority is measured
  against that same heuristic, so the primary and the safety comparison stay paired. This is
  the bar with the most suppression, not the safest one; the safety block reports every
  heuristic so a reader can see the difference.
- **Real-case test.** The one-time test on the 119 FEDS starts is descriptive, as ADR-028
  intended: the comparator is fixed before the run (`--comparator-heuristic`, the synthetic
  acceptance comparator) and no pass/fail is produced per group.

### ADR-030 addendum — SimFire observation, line strength and benchmark details, recorded 2026-11-09

From the review of PR #12 (TASK-023), fixed before any rerun.
- **Observation (§1).** gridMET is daily, so two 12h segments often share one daily record;
  "the previous segment" still showed the upcoming forcing in 244 of 396 TRAIN decisions.
  At decision k the policy and the heuristics now see the latest gridMET day strictly before
  segment k's day; decision 0 sees a pre-start record (the day before segment 0), which the
  weather sampler now writes. Weather files without it are refused, so stage 1 must
  regenerate the weather.
- **Line strength (§2).** Pinned SimFire subtracts the line attenuation on every update even
  with no fire nearby, so an idle line banks negative burn and becomes a near-absolute
  barrier. Line burn amounts are now floored at zero, and the attenuation is scaled by the
  internal step and by 1 / ros_multiplier, so a line holds iff the effective spread reaching
  it stays below 980 ft/min, independent of the step, the multiplier and the time since
  placement.
- **Benchmark (§4).** The best heuristic is chosen among the scripted heuristics only; the
  random legal line already has its own primary contrast. The six primary tests use exact
  sign-flip p-values (Monte Carlo above 22 changed scenarios) with Holm correction. PPO
  checkpoints, including fine-tuning bases, are loaded only when their training receipt
  matches the run's settings; legacy checkpoints need an explicit, recorded flag in the
  benchmark and are refused for fine-tuning.
- **Split guard.** The SimFire no-op runner and evaluator use the same freeze guard as the
  environment and benchmark (allowlisted record, every simulator field, weather hash) and
  accept only the 5-minute step.

### ADR-030 addendum — FEDS `t` is a local-solar overpass label; duplicate removed, accepted 2026-11-09

From TASK-027, before any stage-1 run. Evidence and links:
[SimFire environment record](../research/SIMFIRE_ENVIRONMENT.md).
- **Finding.** FEDS-CONUS was built with fireatlas v1.4.1, which assigns each VIIRS detection
  to AM or PM by local solar hour (UTC + longitude / 15) and writes the label as hour 0 or 12
  without a zone. `t` is therefore the AM/PM overpass label (SNPP near 01:30 and 13:30 local
  solar time), not a UTC instant. The earlier mapping read it as UTC, which put every 00:00
  state about 8–10 h too early and moved 236 of 472 segment days and 66 pre-start days by one
  day.
- **Decision (user, option 2 of three proposed).** A FEDS state at `t` is the overpass at
  01:30 (AM) or 13:30 (PM) local solar time at the case's weather sample point, converted to
  UTC with longitude / 15 (`feds_overpass_utc`). Segments and the pre-start record are built
  from that instant in one function. Keeping UTC (option 1) was rejected as contradicted by
  the source; a fixed MST reading (option 3) gives the same daily labels on this cohort, but
  only because of its longitude range.
- **Robustness.** Segment midpoints stay at least 3.2 h from the MST day boundary across
  the cohort (minimum 3.235 h, at the westernmost case), so the daily labels do not depend
  on the equation of time or swath-edge spread that longitude / 15 ignores. The observed
  daily record always ends before its decision's segment starts (at least 1.3 h). An
  overpass that falls on another UTC date than the label is refused, because fireatlas
  dates `t` by the UTC acquisition date.
- **Guards.** Weather files must state `temporal_mapping.feds_time_reference` =
  `feds_t_viirs_overpass_local_solar/v1`, or loading is refused. Real-case CA episodes start
  at segment 0's UTC start, and a naive FEDS time is never parsed as UTC.
- **Effect on the §1 observation addendum.** Under this mapping each daily record covers two
  consecutive segments. That addendum's "244 of 396" was 99 decision-0 cases plus 145 of 297
  later decisions where the previous segment shared the upcoming day, under the UTC reading.
  On the 98 TRAIN cases it is now 150 of 294 later decisions; decision 0 shows the pre-start
  day, so it never shows forcing. With the strictly-earlier rule, the observed record changes
  at 144 of 294 later decisions, and in AM-start cases decisions 0 and 1 both observe the
  pre-start day. This is the intended information lag, not a new rule.
- **Duplicate (§6).** It is implemented in the manifest generator as a rule (lowest
  `fod_id` per FEDS fire, keyed like the crosswalk by fireID and start time, because
  FEDS-CONUS numbers fires per yearly file), with excluded records listed in the manifest; columbus is
  dropped and TRAIN has 98 cases. The generator also refuses a FEDS fire joined from both
  TRAIN and VALIDATION. §6 did not ask for this; it is a leakage guard, and no such case
  exists.
- **Regenerated weather.** sha256 `7a51aadd46b894d9cd80835d7953107271b3182c776d7bb464d7abae826afac1`
  from manifest `013be9a1632abcbc29d86f4bc16af89d3c074503f5899d1e39903d76ec2c28d5`. All
  118 cases have a pre-start record and one cell each (118 distinct, at most 2.80 km). The
  receipt is the [weather coverage report](../../reports/real-fire-data/feds-gridmet-weather-coverage-v1.json),
  which compares the file with the defective file `7b0aa405…`: 3 distinct cells for 119
  records, no pre-start, and 115 of 118 cases on another cell.
- **Real-case test count.** "The 119 FEDS starts" in the synthetic CA addendum above now
  means the manifest's 118 starts; the stage-3 run has not happened.

### ADR-030 addendum — autonomous stages 1 and 2, accepted 2026-11-09

The user (Harun) decided this on 2026-11-09, after PR #15 (TASK-027) was merged and before
any stage-1 run. It replaces §7's "each stage needs the user's explicit go-ahead" for
stages 1 and 2 only.
- **Stage 1** may run without a further go-ahead: the gate on TRAIN, the freeze, and one
  VALIDATION score.
- **Stage 2** may follow without a further go-ahead **only if stage 1 passes**: the SimFire
  benchmark and budget study, run locally, with 10 seeds and the §4 plan.
- **If stage 1 fails**, the agent records FAIL, freezes nothing, does not score VALIDATION,
  and stops for a decision.
- **Spread ordering.** Stage 2 keeps `spread_aggregation="last_write"` (pinned SimFire). The
  number of episodes where a line burns more than no-op is reported as a known limitation;
  `"max"` would need its own decision and gate.
- **Merges stay with the user.** Agents may push branches and open PRs, with an independent,
  narrow-context review.
- **Unchanged:** stage 3 still needs the user's decision, and TEST 2024 stays closed. No gate
  rule, candidate, metric or statistic may change after a result is seen.

The agent prompt is [HANDOFF_STAGE_1_2](../HANDOFF_STAGE_1_2.md).

## ADR-031 — stage 1 result: growth gate PASS on TRAIN, WAF 0.10 / ROS 1.0 frozen, VALIDATION scored once, recorded 2026-11-09

Stage 1 of TASK-026, run under the autonomy addendum above. This is the first gate result on
the corrected inputs (weather `7a51aadd…`, manifest `013be9a1…`, metrics
`feds-spread-metrics/3`). It replaces the gate results of ADR-022–024. Nothing in ADR-030 §3
was changed after a result was seen.

**Fixed before the runs.** The selection script and its tests were committed before any
candidate ran (commit e988493). Two details that §3 leaves open were fixed there: the
tie-break "mean absolute area error" is taken over all TRAIN case-timepoints, as in ADR-022,
and a tie on both criteria stops the selection for a user decision. Neither was needed.
The 17 TRAIN runs were made from that commit and the VALIDATION run from de0e42f, both with
a clean tree; `src/`, the evaluator and the runner are the same as on `main` at 7be6b56.

**TRAIN gate (17 candidates × 98 cases, seed 0, 5-min step, lifetime 90 min).**
- Every candidate completed 98/98 cases without errors. The strata are the same for all:
  82 growing and 16 non-growing cases. The ellipse scores a mean case growth IoU of 0.0258
  and adds cells in every case.
- 8 of 17 pass. 7 fail on map-edge contact (WAF .20 and .605 at ROS 1.0; WAF .40 at every
  ROS; WAF .20 at ROS .5 and .7). 2 fail on growth IoU below the ellipse (WAF .05 at ROS .35
  and .5).
- **Selected: WAF 0.10 / ROS 1.0**, growth IoU 0.0958 on growing cases against 0.0258
  (+0.0700), no edge contact. Next passing candidate: WAF .05 / ROS 1.0 at 0.0706. WAF .20 /
  ROS 1.0 scores 0.0992 but touches the map edge in 14 cases, so the rule excludes it.
- Of the 82 growing cases, SimFire is ahead of the ellipse in 59, behind in 19 and tied in
  4. In 10 of the 82 it adds no cell by +48h; none of those is among the 59. Median case
  growth IoU is 0.072 against 0.007.

| WAF | ROS | Growth IoU (growing) | Edge-contact cases | Mean abs. area error (ha) | Non-growing overgrowth (ha) | Gate |
|---:|---:|---:|---:|---:|---:|---|
| 0 | 1.0 | 0.0545 | 0 | 2,345 | 1,513 | pass |
| .0025 | 1.0 | 0.0548 | 0 | 2,348 | 1,533 | pass |
| .01 | 1.0 | 0.0570 | 0 | 2,343 | 1,567 | pass |
| .025 | 1.0 | 0.0602 | 0 | 2,448 | 2,578 | pass |
| .05 | 1.0 | 0.0706 | 0 | 2,726 | 4,005 | pass |
| **.10** | **1.0** | **0.0958** | **0** | **4,120** | **8,976** | **pass, selected** |
| .20 | 1.0 | 0.0992 | 14 | 8,389 | 18,487 | edge |
| .605 | 1.0 | 0.0483 | 76 | 34,578 | 40,100 | edge |
| .05 | .35 | 0.0071 | 0 | 2,367 | −31 | below ellipse |
| .20 | .35 | 0.0317 | 0 | 2,387 | 1,564 | pass |
| .40 | .35 | 0.0684 | 8 | 3,619 | 5,273 | edge |
| .05 | .5 | 0.0120 | 0 | 2,356 | 108 | below ellipse |
| .20 | .5 | 0.0649 | 1 | 2,781 | 4,123 | edge |
| .40 | .5 | 0.0818 | 21 | 6,440 | 10,978 | edge |
| .05 | .7 | 0.0306 | 0 | 2,417 | 900 | pass |
| .20 | .7 | 0.0932 | 6 | 4,353 | 9,625 | edge |
| .40 | .7 | 0.0796 | 34 | 11,858 | 17,921 | edge |

Non-growing overgrowth is the mean SimFire growth beyond observed growth at +48h per
non-growing case.

**Freeze.** `configs/frozen/feds-simfire-growth-gate-freeze-v1.json` (sha256 `7639e3a9…`)
states all six simulator fields, the weather and manifest hashes and the gate report hash.
It was added to the VALIDATION allowlist in the same commit (de0e42f), before any VALIDATION
scoring.

**VALIDATION, scored once (20 cases, not used for selection).** 20/20 without errors, no edge
contact, 18 growing and 2 non-growing. Growth IoU 0.0983 against the ellipse's 0.0278
(+0.0705); SimFire is ahead in 13 of 18 growing cases and adds no cell in 2. Mean overgrowth
on the two non-growing cases is 823 ha.

**What the PASS does and does not show.**
- It shows that, under the rule fixed in ADR-030, SimFire places new growth better than a
  fixed geometric ellipse on fires that grew, on TRAIN and again on VALIDATION.
- The ellipse is a low bar. By +48h it adds a mean of 23 cells on the growing TRAIN cases,
  where FEDS observed 1,219 (median 404); on VALIDATION 24 against 700. The no-wind candidate
  (WAF 0) also passes, at 0.0545. At ROS 1.0 growth IoU rises with WAF up to .20, so the
  selected WAF .10 is the highest one in the list that keeps every fire off the map edge.
- On growing fires the selected setting also grows too much: a mean of 2,193 cells by +48h
  against 1,219 observed (1.8×). Pooled over the four timepoints, 18% of its new cells are
  inside observed growth and it covers 26% of observed growth (VALIDATION: 18% and 24%).
- Both growth IoUs are below 0.10. The selected setting overgrows contained fires: on the 16
  non-growing TRAIN cases the no-op run adds about 2,770 cells (8,976 ha) more than FEDS
  observed by +48h. Mean absolute area error is 4,120 ha against 2,371 ha for persistence;
  full-mask IoU is 0.355 against 0.532 on TRAIN and 0.406 against 0.543 on VALIDATION. The
  superseded ADR-022 strict screen would still fail.
- The frozen record is therefore a free-burning scenario that passes the pre-set gate, not a
  calibrated or physically validated spread model. Stage 2 results inherit this limit.

**Consequence.** Stage 2 (SimFire benchmark and budget study, ADR-030 §4) proceeds with this
record. Merges and stage 3 stay with the user; TEST 2024 stays closed.

Evidence: [TRAIN gate summary](../../reports/real-fire-data/feds-simfire-train-growth-gate-v1.json),
[VALIDATION score](../../reports/real-fire-data/feds-simfire-validation-growth-gate-v1.json),
[freeze record](../../configs/frozen/feds-simfire-growth-gate-freeze-v1.json), EXP-019 in the
[experiment log](../research/EXPERIMENT_LOG.md).

**Review follow-up (2026-11-09, PR #17).** An independent reviewer with narrow context
recomputed every number and hash from the local full reports and found no blocker. Changed
after the review, without touching the rule, the candidates, the TRAIN summary or the freeze
record (their hashes are unchanged):
- The reading above now states how small the ellipse is, the WAF 0 pass, the 59/19/4 split
  and the overgrowth on growing fires.
- The VALIDATION summary is now written by a committed, tested script
  (`scripts/summarize_feds_validation_gate.py`). It restates the existing full report and
  scores nothing again; `scored_utc` is the run time and `code_commit` the run's commit.
- The selector also refuses a report with another metrics version or without the four
  timepoints per case, and tests pin every configuration check, the tie-break over all
  timepoints and the consistency of the committed freeze record with the gate summary.
- Known and left as is: the strata test `observed >= 1.10 × initial` is evaluated in floating
  point (`scripts/evaluate_feds_train_noop.py`), so a fire at exactly 1.10× would count as
  non-growing. No TRAIN or VALIDATION case sits on that boundary, so no stratum or result
  depends on it. The gate code was not edited after the result; an integer comparison is a
  later fix.
- Stage 2 training was started from the freeze commit while this PR was being written and
  reviewed. The autonomy addendum ties stage 2 to the gate result, not to the review; the
  stage-2 branch is brought up to date with this branch before its PR.

## ADR-032 — stage 2 result: no primary test rejects; base PPO is not distinguishable from a random legal line or the best TRAIN heuristic, recorded 2026-11-10

Stage 2 of TASK-026 (ADR-030 §4), run under the autonomy addendum with the ADR-031 freeze
record (WAF 0.10 / ROS 1.0, sha256 `7639e3a9…`). It replaces the results of ADR-025–027.
Nothing in ADR-030 §4 was changed after a result was seen: seeds, steps, budgets, contrasts,
tests and the heuristic rule are as written there.

**Fixed before VALIDATION.** The analysis, including the count of line episodes that burn
more than no-op, was committed before any policy finished training and before any benchmark
(f51d96d, six minutes after seed 11 started from de0e42f). After the TRAIN benchmark, the
best TRAIN heuristic, the TRAIN report hash and the 40 checkpoint hashes were committed as a
[lock](../../reports/real-fire-data/feds-simfire-budget-validation-lock-adr030-v1.json)
(c014cf1). VALIDATION was benchmarked once, from that commit with a clean tree. The commit
was local until the branch was pushed after the run (17:42 UTC), so its time is not attested
by GitHub. Its content can be checked without the timestamp: the heuristic follows
mechanically from the TRAIN report and every checkpoint file predates both benchmarks.

**Training.** Seeds 11–20, as in ADR-026: a base MaskablePPO at B=2 (8,064 decisions) and
three 3,024-decision fine-tunes per seed (B=1, B=4, matched control B=2), 40 policies and
171,360 decisions on the 98 TRAIN cases. Every checkpoint has a verified training receipt;
no legacy checkpoint was used.

**Best TRAIN heuristic.** At B=2 on TRAIN (98 fires, 17,248 episodes, no errors)
`advancing_front` lowers added burned area by 194.4 ha against no-op and `downwind` by
187.7 ha, so `advancing_front` is the comparator. The margin is 6.7 ha on a no-op mean of
7,416 ha.

**VALIDATION, once (20 fires × 44 policies × B ∈ {0,1,2,4} = 3,520 episodes, no errors).**
At B=0 every policy equals no-op. No-op adds a mean of 3,464 ha per fire (median 685 ha).

Primary family, seed-averaged deltas in ha (negative = less burned), two-level bootstrap 95%
CI, exact two-sided sign-flip p, Holm across the six tests at α = .05:

| Test | Delta (ha) | 95% CI | p | Holm p | Scenarios better / worse | Without the scenario with the largest absolute delta |
|---|---:|---|---:|---:|---:|---:|
| B=1 base − random legal line | −5.5 | [−26.1, +19.1] | .514 | 1.000 | 10 / 5 | −11.6 |
| B=1 base − `advancing_front` | −14.9 | [−37.6, +1.2] | .024 | .145 | 10 / 5 | −11.6 |
| B=2 base − random legal line | +13.6 | [−83.1, +128.7] | .785 | 1.000 | 9 / 6 | −27.9 |
| B=2 base − `advancing_front` | −2.1 | [−89.5, +75.8] | .981 | 1.000 | 6 / 9 | +24.7 |
| B=4 base − random legal line | +40.4 | [−121.8, +242.0] | .778 | 1.000 | 9 / 6 | −39.9 |
| B=4 base − `advancing_front` | −36.8 | [−153.4, +51.4] | .478 | 1.000 | 6 / 9 | −2.7 |

**No test rejects.** Every two-level interval includes zero. Four of the six point estimates
favour PPO and two favour the random line. The smallest raw p (.024, B=1 against
`advancing_front`) does not survive the correction. In each test 15 of the 20 scenarios
change.
- *Leave-one-out.* ADR-030's "largest scenario" is implemented as the scenario with the
  largest absolute delta in that contrast (turkey, niarada, ant or beehive here), not the
  largest fire. Three of the six estimates change sign without it. Without the largest fire
  (newell-road, 23,811 ha under no-op) the estimates are −6.7, −14.0, +17.5, −8.1, +55.4 and
  −36.5 ha, in table order, and none changes sign.
- *Seed-only interval.* The t-interval over the ten per-seed means, which ignores scenario
  variation and is not the pre-set interval, excludes zero once: B=4 base − random legal line,
  [+1.6, +79.1] ha, against PPO.

Secondary, budget fine-tuning (same inference, no correction):

| Contrast | B=1 | B=2 | B=4 |
|---|---|---|---|
| fine-tuned − frozen base | −5.2 [−19.8, +2.1], p .053 | +8.4 [−24.2, +63.2], p .378 (control) | +5.2 [−13.8, +30.7], p .367 |
| fine-tuned − matched control | −8.0 [−29.4, +6.3], p .028 | — | −0.1 [−79.3, +73.5], p .992 |

Fine-tuning shows no measurable gain. The B=1 estimates are a few hectares with intervals
that include zero.

Sanity checks against no-op (not part of the family):

| Policy | B=1 | B=2 | B=4 |
|---|---:|---:|---:|
| frozen base PPO (10 seeds) | −24.8 [−47.7, −7.0] | −102.0 [−184.6, −37.2] | −193.9 [−331.2, −85.0] |
| `advancing_front` | −9.9 | −100.0 | −157.1 |
| `downwind` | −45.7 | −142.6 | −280.4 |
| random legal line | −19.3 | −115.7 | −234.3 |

Every policy family burns less than no-op on average, by 0.3–8% of the no-op mean. Single
policies do not always: `base-s18` and its three fine-tunes burn 7.3 ha more than no-op at
B=1. Base PPO is in the same range as the scripted rules and is never the best: `downwind` is
ahead at every budget.

**Line episodes that burn more than no-op.** 48 of 2,379 episodes with at least one line
(2.0%), in 3 of the 20 scenarios; mean excess 64 ha, largest 476 ha. For base PPO: 7 of 194
at B=1, 5 of 193 at B=2, 0 of 192 at B=4. The heuristics have such episodes too (`downwind`
5, `advancing_front` 2, random legal line 1). No episode without a line differs from no-op.
This is the known effect of `spread_aggregation="last_write"` in pinned SimFire, which stays
as it is.

**What the trained policies do (descriptive, looked at after the result).**
- Seven of the ten base policies open with the same action in every VALIDATION episode
  (action 7 for seeds 12, 14 and 20; action 6 for 16 and 19; 4 for 13; 3 for 18; action k is
  sector k−1 in the code). The 40 PPO policies show 10 distinct behaviours on VALIDATION and
  15 on TRAIN; many fine-tunes act exactly like a base policy.
- Three fine-tunes (`ft-b1-s11`, `ft-b2-s13`, `ft-b4-s11`) never place a line, on VALIDATION
  or on TRAIN, and `base-s11` places none in 21 of its 60 VALIDATION episodes. They are part
  of the fine-tuning contrasts and of the upper edge of the bands in the figure.
- So after 8,064 decisions most seeds have learned one fixed direction, not a response to the
  fire or the weather. Seed variation here is mostly variation in which direction was picked.
- The random legal line is a single realization: the benchmark seed restarts its stream in
  each scenario and the stream continues across budgets. It therefore repeats the same
  actions in most scenarios: action 7 in all 20 at B=1; 6 then 5 in 12 and only 6 in 8 at
  B=2; 3, 3, 1, 1 in 8 and a single 5 in 8 at B=4. The contrast against it compares PPO with
  one arbitrary set of directions, not with an average over random placements.
- On TRAIN, the fires it was trained on, base PPO (−175.1 ha at B=2) is also behind
  `advancing_front` (−194.4), `downwind` (−187.7) and the random line (−205.6).

**Reading.** In this simulator a line helps a little on average, and a policy trained for
8,064 decisions is not distinguishable from a random legal line or from the best TRAIN
heuristic at any budget. That is weaker than "PPO is not better": the intervals are wide. Budget fine-tuning adds nothing measurable. With 20 scenarios and
scenario-level effects that one fire can reverse, differences of the order of ±100 ha at B=2
cannot be excluded. This is a simulator result on the ADR-031 free-burning record (which
overgrows contained fires); it is not evidence about real suppression.

**Deviations and operations.**
- Time. The handoff expected 35–40 min per seed; the first seed took 95 min (about 3
  decisions/s at WAF 0.10). The projection exceeded the 12 h stop rule, so the run stopped
  after seed 11 and continued unchanged on the user's go-ahead (2026-11-09). Training took
  870.6 min of wall clock in total.
- Seed 11 was trained from the freeze commit (de0e42f), seeds 12–20 and the TRAIN benchmark
  from e82a1ee; the training and benchmark code is identical between the two.
- The user stopped the training once (2026-11-10). One fine-tune in progress was lost and
  retrained; finished checkpoints were kept, as the experiment script skips them.
- At the user's request, benchmark workers ran at low priority and some were suspended and
  resumed with SIGSTOP/SIGCONT, in the TRAIN benchmark and for 74 min in the VALIDATION
  benchmark. Each benchmark is still one process and one report. The TRAIN report's
  `runtime_minutes` is 247. VALIDATION took 104 min of wall clock, about 30 min of it
  working; its `runtime_minutes` (93) is a monotonic clock that missed about 11 min.
  VALIDATION used 4 workers instead of 7.
- The figure script printed "gate FAIL, nije mjerodavno" for every record. Its title now
  follows the record's gate status; the data in the figure did not change. The y-axis of the
  figure starts near 3,180 ha, not at zero, and each band is the range of per-seed means.
- The lock file was written by ad hoc code that calls the committed selection function; no
  committed script writes it. The run record script checks it against the analysis, the TRAIN
  report and the receipts.

**Consequence.** Stage 2 is complete. Stage 3 (synthetic CA) does not start without the
user's decision on the primary simulator and on the CA observation (ADR-030 §7, handoff §8).
TEST 2024 stays closed.

Evidence: [analysis](../../reports/real-fire-data/feds-simfire-budget-benchmark-adr030-v1.json),
[run record with training receipts](../../reports/real-fire-data/feds-simfire-budget-run-record-adr030-v1.json),
[lock](../../reports/real-fire-data/feds-simfire-budget-validation-lock-adr030-v1.json),
[figure](../../reports/real-fire-data/feds-simfire-budget-benchmark-adr030-v1.png), EXP-020 in the
[experiment log](../research/EXPERIMENT_LOG.md).

**Review follow-up (2026-11-10, PR #18).** An independent reviewer with narrow context
recomputed the six primary tests, the secondary and no-op contrasts, the heuristic choice,
the line-burns-more counts, the behaviour counts and every hash with their own code, and
found no blocker and no sign of a second VALIDATION run or a protocol change. Changed after
the review, without touching the analysis, the lock or any result:
- Wording: "not distinguishable from" in headings where the text said "not better than";
  the leave-one-out description; when the counter was committed; that the lock commit was
  local during the run; the random line's actions per budget; action indices instead of
  "sectors"; the VALIDATION wall time.
- Added: the three fine-tunes that never place a line, single policies above no-op, the
  result without the largest fire and the seed-only interval at B=4.
- The run record script now compares the lock with the start of the VALIDATION benchmark,
  ties the analysis to the VALIDATION report by value, lists policies that never place a
  line and names the figure's commit separately. The record was regenerated (schema 1.1).
- Left as is: no test pins the bootstrap percentile level or the figure title.


## ADR-058 — Sažeta integracija umjesto cijele istraživačke historije (2026-11-24)

Korisnik traži maksimalno smanjenje nerelevantnih izmjena. [Plan](../research/CA_CORE_INTEGRATION.md)
prethodi izdvajanju. Arhivska grana `codex/separate-clip-pilot`/c4062a84 i lokalni
artefakti ostaju sačuvani; nova `codex/ca-core-integration` kreće izmainf96f744f.
Ostaju provjerene runtime ispravke, observation/CA/common-control interfejsi i testovi.
Optimizer/offline pretrage i opširni izvještaji ne ulaze u ovu integraciju. Sačuvati
jedan kompaktan nalaz/provenance, bez dupliranja ranijih ADR033–057 iz arhivske grane.
Encoder izvući bez numeričke promjene; puni testovi/parity/smoke/knowledge prije predaje.
Runtime PASS ne dokazuje fizičku validaciju ili RL prednost; nema novog treninga ili
otvaranja realnih holdouta. Stvarni merge dolazi poslije konkretnog pregleda manje grane.

Dopuna ADR-058: TASK046finalS5,11%/CA6,36%, oba frozenkriterija false; nema nove optimizer
iteracije. Lokalni stored-data audit6modela/3072steps/384clipupdates/96putanja i
nezavisna statistika PASS. Manja jezgra: encoder456opažaja byte-exact, native2backend
no-op/finalmaske identične arhivi;326pinned/311modern(3skip)/248core(35skip) PASS.
Ovo nije freshfullrestore96putanja ili fizička validacija. Dalje review manje grane
i odluka o mergeu, zatim odvojeni CAcontrol/native parity ugovor.

## ADR-059 — Jedan action-value pokušaj prije odluke o mergeu (2026-11-28)

Korisnik želi pokazati blizak ili bolji učinak prije mergea. Odobrava nastavak malog
lokalnog istraživanja; [TASK-047 plan](../research/ACTION_VALUE_PILOT.md) i JSON dizajn
zamrznuti su prije koda/novih ishoda. Jedan shared-direction ridge po backendu,
isti45/16TRAIN i B1/48h, potpune početne kontrafaktualne oznake umjesto PPO uzorkovanja.
Near: ≥90% najjače od zamrznutih referenci i donja paired bootstrap granica ≥−2pp;
better: donja granica >0. Sve reference ponovo birane unutar bootstrap uzorka.
Razvojni nalaz, ne fizička validacija; nema novog PPO-a ili otvaranja holdouta.
Ovaj izuzetak od završene B1 faze u ADR-058 ne mijenja njene negativne rezultate.
PR22 ostaje neizmijenjen, nova grana `codex/action-value-pilot`; bez mergea.

## ADR-060 — Action-value pokušaj završen: povoljan CA prosjek, nepotvrđena prednost (2026-11-28)

[TASK-047 dopuna](../research/ACTION_VALUE_PILOT.md) po planu eb96badb; numerički kod
17ef653f prije prvog fittinga/razvojne ocjene. Tehnička ispravka front reference
dbcddb6d prethodila je fittingu, poslije prvo padajućeg testa i 61/61 početnih
parity provjera. Kandidat, podaci, kriteriji i alpha nisu podešavani po rezultatu.

Jedan deterministički model po backendu; 39 od 45 joint-positive fitting požara,
16 razvojnih, primarno istih 14 s pozitivnim no-opom u oba simulatora. Run 4,23 min.
CA selektor 14,74% saved prema max-reference 9,49% (155,4% učinka), SimFire
2,40% prema 11,29% (21,3%). CA bira šest smjerova i dva no-opa. Opisni raspon
learner−max-reference CA [−10,42; +9,96] pp, SF [−26,78; −2,07] pp; reference se
ponovo maksimiziraju u svakom uzorku. Oba frozen near/better kriterija false.
Povoljan CA razvojni signal nije dokaz neinferiornosti, PPO napretka, fizičke
validacije ili adaptacije budžetu; primarno poređenje ostaje B1 početni potez.

[Nalaz i svi slučajevi](../../reports/real-fire-data/action-value-summary-v1.json).
1098 stored mask-score ishoda, dva fit-only refita, 32 razvojne odluke i zasebna
statistika audit PASS; 16 dodatnih fresh SF replayeva PASS, svi CA ishodi fresh
u ovom runu. 337 pinned, 322 modern (3 skip), 259 core (35 skip), 15 knowledge,
CLI/strict PASS. Arhiva i mali PR22 ostaju sačuvani, bez mergea/novog treninga.
Zatvoriti ovaj pokušaj bez novog kandidata; šira provjera CA i native parity
traže sljedeći zaseban plan. VALIDATION/TEST2024 ostaju zatvoreni.

## ADR-061 — Šira provjera fiksnog action-value nalaza (2026-11-28)

Korisnik traži širu provjeru nakon ADR-060. [TASK-049 plan](../research/ACTION_VALUE_ROBUSTNESS.md)
6edb724c prethodi kodu i novim ishodima. Postojeći CA model ostaje zamrznut na
istih 16 požara kroz spread replike0/1/2. Sekundarno LOO61 u oba backend-a koristi
isti learner/alpha10, svaki požar isključen iz fittinga i skaliranja svog folda.
Dodati fitting-only izabranu referencu; čuvati sve ishode, omjere i delete-one
osjetljivost. Bootstrap klaster je požar, ne replika ili fold-fit. Raniji near/better
uslovi ostaju; nova analiza je razvojna, s preklapajućim fitovima i bez nezavisnog
holdouta. Nema novog kandidata, pretrage parametara, PPO treninga ili mergea.
Max3nice19 radnika plus koordinator; stvarni VALIDATION/TEST2024 ostaju zatvoreni.

## ADR-061 — Šira provjera istog action-value algoritma (2026-11-28)

Korisnik izričito traži širu provjeru nakon ADR-060. [TASK-049 plan](../research/ACTION_VALUE_ROBUSTNESS.md)
prethodi novim ishodima. Primarno postojeći CA model bez fittinga na istih16požara,
replike0/1/2 sa paired-fire statistikom. Sekundarno isti algoritam/alpha10, svih61
TRAIN u LOO po požaru, oba backenda i fitting-only izabrana referenca. Čuvati sve
foldove/replike i raspon osjetljivosti na pojedinačni požar. Bez novih kandidata,
parametara, stvarnih holdouta ili promjene postojećih rezultata. Razvojno,
ne nezavisna fizička/RL validacija. TASK048 native parity ostaje zaseban prijedlog.


## ADR-062 — Šira provjera završena: pozitivan CA prosjek uz spread nestabilnost (2026-11-28)

TASK-049 po planu6edb724c i kodu e8ac6763 prije novih ishoda; nema izmjene learnera,
alpha10, pragova ili izbora najboljeg seeda. Pilot r1/r2 PASS8,08s, puni32run
završen138,93s. Zamrznuti model/16požara kroz3širenja daje10,76% prema8,70%
najjače reference (+23,8% relativno), isti14joint-positive; svaka realizacija
prvo ulazi kao postotak unutar požara. R0=14,74/9,49%, R1=5,24/12,43%,
R2=12,32/7,62%: jedna realizacija jasno slabija. Aggregate opisni raspon prema
max-reference [−4,58;+5,26]pp; near/better false.

LOO61, isti53joint-positive: CA14,15% prema11,09% (+27,6%, raspon[−2,56;+7,58]pp),
SimFire2,21% prema7,30% (raspon[−11,68;−1,28]pp). Svih122foldova isključuje svoj
požar iz fittinga i skaliranja; fitting-only izbor reference potvrđen. Svi61ostaju
u apsolutnom/pooled obračunu. CA prosječni efekt ostaje pozitivan pri svakoj
pojedinačnoj delete-one ocjeni bez refita: frozen[0,37;3,21]pp iLOO[1,66;4,22]pp.
To nije nezavisan holdout, potpuna nesigurnost refittinga ili potvrđena prednost.

[Plan/nalaz](../research/ACTION_VALUE_ROBUSTNESS.md),
[kompaktan izvještaj i svi slučajevi](../../reports/real-fire-data/action-value-robustness-v1.json).
Audit1098parent+288novih mask-score ishoda,48frozen putanja i122fit-only refita/
modelhasha/statistike PASS. Oba stara modela ostala byte-identična. Ovo opravdava
nastavak CA istraživanja uz ograničenja; ne dokazuje PPO/budget korist ili fizičku
validaciju. Zatvoriti TASK-049 bez nove pretrage; holdouti i merge ostaju zatvoreni.

Završna provjera ADR-062:344pinned/0skip,329modern/3skip,266core/35skip,
15knowledge/CLI/strict85Markdown PASS. Samo kompaktan izvještaj i izvori u Gitu;
maske i NPZ težine ostaju lokalno.

Operativna dopuna ADR-062: legacy344assertionsOK, ali Python je zatim zapeo u
finalization/GC. Sample sačuvan lokalno, vlastiti test PID zaustavljen SIGTERM-om,
exit143; ne tvrdi se clean legacy exit0. Modern/core/CLI/knowledge i numerical
run/audit clean exit. Nalazi i pragovi nisu mijenjani zbog runtime gašenja.

## ADR-063 — TASK-048 faza A: paritet native CA i bridgea zapisan; opcije za fazu B (predloženo, 2026-12-06)

**Status:** predloženo. Faza A je specifikacija; o fazi B odlučuje tim prije bilo kakve
izmjene ponašanja ili treninga.

**Kontekst.** Svi learning rezultati od TASK-040 do TASK-049 su na common-control bridgeu
(B=1, jedna trenutna linija, 4 × 12 h). Native CA (ADR-028) je drugi zadatak: roster
jedinica, satne odluke, gradnja kroz vrijeme i sigurnost. Razlike nisu bile sistematski
zapisane, a glavno pitanje predmeta (prilagodba budžetu) traži jasno definisan budžet.

**Odluka faze A.** Zapisana je matrica od 17 razlika (P-01–P-17) u
[CA_CONTROL_PARITY](../research/CA_CONTROL_PARITY.md), a 19 karakterizacijskih testova
(`tests/test_ca_control_parity.py`) fiksira sadašnje ugovore. Kod, dinamika, nagrada i
opažanja nisu mijenjani. Nema novih brojki o učinku politika.

**Najvažniji nalazi.**
- Gorivo 91 (urbano) u native CA gori s težinom ×50, a u bridgeu postaje negorivo. Zato
  bridge ne može mjeriti zaštitu prioritetnih područja (TASK-007).
- Isti stvarni požar u dva CA puta ima različit faktor vjetra (0,3 naspram 0,1), izrez
  (128 naspram 256), CRN seed i pravilo repa i kraja epizode. Native i bridge ishodi zato
  nisu uparena simulacija.
- Native opažanje sadrži trenutno vrijeme („perfect-current-forcing“), a bridge prethodni
  zapis.
- „Budžet“ je u nativeu roster jedinica, a u bridgeu broj linija. Ti brojevi nisu
  zamjenjivi.

**Opcije za fazu B.**
- (a) budžetski B-linija režim u native CA, s odlukama na 12 h;
- (b) gradnja linije kroz vrijeme u bridgeu;
- (c) samo usklađivanje P-10–P-13, uz odvojeno prijavljivanje.

Prijedlog autora je (c), zatim (a), uz preregistraciju budžeta i scenarija prije treninga.

**Šta ostaje zatvoreno.** Novi trening, VALIDATION, TEST 2024, budući FEDS holdout i
promjena ranijih nalaza ADR-034–062. Paritet okruženja nije fizička validacija CA.

## ADR-064 — TASK-048 faza B: preregistrovano poređenje opcija (a), (b) i (c) prije ishoda (2026-12-06)

**Status:** prihvaćeno kao plan, prije ijednog analiziranog ishoda. Korisnik je 2026-12-06
tražio da se sve opcije iz ADR-063 isprobaju i da se odluka donese na osnovu mjerenja.

**Odluka.** Opcije se porede na 60 sintetičkih požara (seedovi 70000–70059, mapa 256×256,
vjetar 0,1). Sve varijante dijele teren, početak, vrijeme, CRN seed i horizont 48 h + 12 h:
- `instant` (referenca, bit-identičan `CABridgeEnv`);
- `timed` (opcija b);
- `timed_s2` (sekundarna, efekat udaljenosti);
- `dispatch` (opcija a).

Politike su 8 fiksnih sektora i `downwind`, za B ∈ {1, 2, 4}. Učenja nema.

**Pravilo.**
- Varijanta je prihvatljiva ako upareni `downwind`(B=4) − `downwind`(B=1) ima donju 95%
  granicu > 0 i ako oracle na B=1 iznosi ≥ 1 pp.
- `dispatch` se bira ako je prihvatljiv, ima ≥ 50% najboljeg headrooma i košta ≤ 20×
  `instant`. Inače se bira prihvatljiva nova varijanta s najvećim headroomom, zatim
  `instant`, pa „nijedna“.
- Red usklađivanja P-10–P-13 je potreban ako medijan relativne promjene no-op rasta iznosi
  ≥ 10%.

**Dizajnerske odluke prije ishoda.**
- Udaljenost linije je 4 ćelije za (a) i (b), jer se native ekipa povlači na 2 ćelije.
- U (a) vođa ekipe bira akciju svakih 2 min.
- Linija se ponovo sidri u istom sektoru najviše jednom na sat.

Sve je potvrđeno testovima prije mjerenja. Pilot na 3 odvojena seeda je služio samo za
mjerenje vremena.

**Zatvoreno.** FEDS stvarni slučajevi (ulazi nisu na ovom računaru), VALIDATION, TEST 2024,
trening i merge. Plan, kod i rezultat su na [CA_PHASE_B_COMPARISON](../research/CA_PHASE_B_COMPARISON.md)
i u [zamrznutom zapisu](../../configs/frozen/ca-phase-b-comparison-v1.json).

Operativna dopuna ADR-064 (2026-12-06, prije analize): seed 70033 ni u 16 pokušaja nije
dao požar s 30 ćelija no-op rasta. Takav seed se isključuje i bilježi, bez zamjenskog seeda
(commit `8aaaa76`). Pravilo zavisi samo od no-op rasta. Pokretanje je nastavljeno nad istim
zapisom plana, a 31 već sačuvan slučaj je ponovo iskorišten.

## ADR-065 — TASK-048 faza B završena: studiju budžeta nosi `timed` (opcija b), uz obavezno usklađivanje vjetra i CRN-a (2026-12-06)

**Status:** prihvaćeno mehaničkom primjenom pravila iz ADR-064. Ovim se zatvaraju opcije
iz ADR-063.

**Rezultat.** 59 sintetičkih požara, 6.372 epizode (1 seed isključen); kod `8aaaa76`, plan
`4b387863…`, [izvještaj](../../reports/synthetic/ca-phase-b-comparison-v1.json).

M1 (`downwind` B4−B1, 95% CI):
- `instant`: +4,8 pp [1,8; 8,2];
- `timed`: +1,7 pp [0,1; 3,8];
- `dispatch`: +1,2 pp [−0,04; 3,0], dakle nije prihvatljiv.

Oracle na B=1: instant 45,6%, timed 19,9%, dispatch 10,8%. Headroom na B=1: 23,5 / 12,8 /
8,1 pp. Dispatch: 0 izgubljenih jedinica, 153 bliska susreta, ~3× sporiji.

**Odluka.**
1. **Platforma za studiju budžeta je `timed`.** To je bridge akcija `Discrete(9)` sa
   sljedećim pravilima:
   - jedna budžetska jedinica je 12 h rada jedne ekipe od 20 ljudi NWCG brzinom u izabranom
     sektoru;
   - udaljenost 4 ćelije, bez putovanja;
   - ponovno sidrenje u istom sektoru najviše jednom na sat;
   - odluke na 0/12/24/36 h, horizont 48 h + 12 h repa;
   - naplaćena netežinska šteta prema no-opu s istim seedom.

   `instant` ostaje samo referenca, jer je optimističan (linija se pojavi odmah). `dispatch`
   je tijesno drugi i ostaje razvojni kandidat, ne platforma.
2. **Usklađivanje (c), obavezno za svako poređenje backendova ili verzija:**
   - P-12: jedan faktor vjetra; promjena ×3 mijenja no-op rast za 566%;
   - P-13: isti CRN seed (54%);
   - P-10: isti raster i indeksiranje ćelija. Efekat od 47% je promjena slučajnih brojeva
     zbog indeksiranja po ćeliji, ne dodir s rubom.
3. **P-11 (urbano)** nije materijalan za rast vatre na ovom uzorku (0%). Ostaje definicijski
   preduslov za TASK-007.

**Tumačenje (nije dio pravila).**
- Realnija gradnja linije smanjuje efekat intervencije, a udaljenost (2 naspram 4 ćelije)
  objašnjava veći dio razlike instant–timed.
- Budžet slabo mijenja ishod na malim sintetičkim požarima (oracle B4−B1 ≤ 2,8 pp).
  Studija budžeta zato treba veće požare ili politiku koja raspoređuje budžet po sektorima.
- Headroom od 12,8 pp pokazuje da postoji prostor za izbor sektora prema stanju.

**Granice.**
- Sintetički požari, fiksne politike i opisna statistika. Nema RL tvrdnje, fizičke
  validacije ni stvarnih FEDS slučajeva.
- VALIDATION i TEST 2024 su zatvoreni.
- Sljedeći koraci (TASK-050–052) traže vlastite preregistracije.

Napomena o numeraciji (2026-12-06): naslov ADR-061 se u ovom fajlu pojavljuje dvaput, s istim
datumom i istim sadržajem (dvije verzije plana TASK-049). Čitaju se kao jedan ADR-061; mjerodavan
je drugi zapis. Tekst se ne mijenja, jer je fajl append-only.

Napomena o numeraciji ADR-066 i ADR-069 (2026-12-06): to su dvije alternative za okruženje
TASK-050, u odvojenim PR-ovima (#26 `timed`, ADR-066; #28 `dispatch`, ADR-069), oba bazirana na
ovom PR-u. Tim spaja tačno jedan, pa u `main`-u ostaje rupa na broju drugog. Zatvoreni PR i
arhivske grane ostaju trag. Brojevi se ne prenumerišu, jer su već citirani.

## ADR-067 — TASK-053: preregistrovana provjera da li budžet djeluje, prije TASK-051 (2026-12-06)

**Status:** prihvaćeno kao plan, prije ijednog analiziranog ishoda. Korisnik je 2026-12-06,
nakon reviewa PR-ova #23–#26, izabrao da se ova provjera uradi prije treninga. ADR-065 ostaje
na snazi; ovo je dodatni uslov prije TASK-051.

**Kontekst.** U izvještaju ADR-065 ni najbolji fiksni sektor po požaru ne dobija mjerljivo
više s 4 smjene nego s 1 na `timed`: oracle B4−B1 = +0,46 pp [−1,1; +2,1]. Na `dispatch` je
taj dobitak +2,3 pp [+0,3; +4,9]. Pravilo ADR-064 je budžet mjerilo samo heuristikom
`downwind`. Studija prilagodbe budžetu traži da najbolji plan reaguje na budžet.

**Odluka.**
- **Uzorak:** 60 sintetičkih seedova (71000–71059), 256×256, vjetar 0,1, no-op rast ≥ 500
  ćelija (do 32 pokušaja). Seed bez takvog požara se isključuje, bez zamjene.
- **Planovi:**
  - B=1: 8 sektora i `downwind`;
  - B=2: svih 64 uređenih parova sektora i `downwind`;
  - B=4: fiksni sektori, `downwind` i pohlepno produženje najboljeg para.
- **Ishod:** metrika faze B.
- **Primarna metrika R1:** izabrani plan svakog budžeta se ponovo igra na drugom seedu širenja
  istog požara, pa je R1 = cross-seed(B4) − cross-seed(B1), 95% bootstrap po slučajevima.
  Oracle na istom seedu je pristrasan naviše i samo se prijavljuje.
- **Pravilo:**
  - varijanta reaguje ako je donja granica R1 > 0 i R1 ≥ 2 pp;
  - `timed` prvi; ako reaguje, TASK-051 ostaje na `timed` s filterom većih požara;
  - inače se `dispatch` pokreće na istim seedovima;
  - ako reaguje samo `dispatch` → prijedlog timu u novom ADR-u;
  - ako ne reaguje nijedna → negativan nalaz.

**Pilot.** 6 odvojenih seedova, samo vrijeme i rast. Svi su dali ≥ 500 ćelija. Vrijeme po
slučaju je ~70 s (`timed`) i ~205 s (`dispatch`).

**Zatvoreno.** FEDS slučajevi, VALIDATION, TEST 2024, trening i merge.
[Plan](../research/BUDGET_RESPONSE_CHECK.md),
[zamrznut zapis](../../configs/frozen/budget-response-check-v1.json) (sha256 `10e098bc…`).

## ADR-068 — TASK-053 rezultat: na većim požarima `timed` reaguje na budžet; TASK-051 ostaje na `timed` (2026-12-06)

**Status:** prihvaćeno mehaničkom primjenom pravila iz ADR-067.

**Rezultat.** 36 sintetičkih požara (24 od 60 seedova isključeno po zamrznutom pravilu rasta),
3.608 epizoda, no-op rast medijan 1.465 ćelija. Kod `72624c7` (ponovljen run, identičan
prvom na `eb993d2`), plan `10e098bc…`,
[izvještaj](../../reports/synthetic/budget-response-check-v1.json).
- R1 (cross-seed B4 − B1): **+12,4 pp [+5,8; +20,0]** → `timed` reaguje.
- R2 (B2 − B1): +9,2 pp [+2,7; +16,7].
- Oracle na istom seedu: +17,4 pp. `downwind`: +7,7 pp.
- `dispatch` nije pokrenut, jer `timed` prolazi.

**Odluka.**
- TASK-051 ostaje na `timed` (ADR-065), sa uzorkom no-op rasta ≥ 500 ćelija (generator kao
  ovdje).
- Plan TASK-051 mora ocjenjivati na drugim seedovima širenja, ne samo na drugim požarima.

**Tumačenje (nije dio pravila).**
- Medijan R1 je samo +1,0 pp (25 pozitivnih, 3 negativna, 8 nula slučajeva), pa je efekat
  koncentrisan na dio požara.
- Najbolji B=1 sektor s jednog seeda daje na drugom seedu 2,8% umjesto 28,2%. Veliki dio
  headrooma na istom seedu, uključujući 12,8 pp iz ADR-065, nije naučiv iz opažanja.
- Najbolji B=2 par u 83% slučajeva koristi dva različita sektora.

**Granice.** Sintetički požari, oracle bez učenja, 36 velikih požara, opisna statistika. Nema
FEDS podataka, VALIDATION-a, TEST-a 2024 ni treninga. [Plan i tumačenje](../research/BUDGET_RESPONSE_CHECK.md).

Naknadna opisna dopuna ADR-068 (2026-12-06): na korisnikov zahtjev je ista procedura urađena
za `dispatch` na istih 36 slučajeva; `instant` je izostavljen.
- `dispatch`: R1 +6,6 pp [+2,2; +12,2], medijan +0,1 pp; headroom na B=4 14,8 pp; ~192 s po
  slučaju.
- `timed`: R1 +12,4 pp, headroom 32,3 pp, ~65 s po slučaju.
- Upareno: R1 `timed` − R1 `dispatch` = +5,8 pp [+1,8; +10,4].

Obje varijante reaguju na budžet, a `timed` daje jači i jeftiniji signal. Ovo je opisno i ne
mijenja odluku; promjena platforme bi tražila novi ADR i tim.
[Izvještaj](../../reports/synthetic/budget-response-descriptive-v1.json).

## ADR-069 — TASK-054: `dispatch` varijanta kao Gymnasium okruženje `dispatch-line-v1` (2026-12-06)

**Status:** prihvaćeno kao tehnički ugovor; bez treninga i bez novog eksperimenta. Ovo je
alternativa B za TASK-050 (PR #28); alternativa A je `TimedLineEnv` (ADR-066, PR #26). Tim
spaja tačno jednu. Ako spoji ovu, prije TASK-051 treba novi ADR, jer se mijenja izbor platforme
iz ADR-065.

**Kontekst.** Korisnik je tražio da obje platforme budu spremne prije odluke. TASK-053
(ADR-068 i opisna dopuna) je pokazao da na većim požarima budžet djeluje i na `timed`
(+12,4 pp) i na `dispatch` (+6,6 pp).

**Odluka.** `DispatchLineEnv` (`src/wildfire_rl/dispatch_control.py`, ugovor
`dispatch-line-v1`) ima isti oblik akcija, budžeta, opažanja od 57 vrijednosti i nagrade kao
platforma iz ADR-065. Naredbu izvršava native ekipa koja putuje, gradi i povlači se, kao
varijanta `dispatch` iz ADR-064. Sigurnost je u `info`. Modul je samostalan: zavisi samo od
zamrznutog `ca_phase_b.py`, ne od `timed_control.py`.

**Dokaz.** 10 testova napisanih prije modula:
- bit-identična reprodukcija zamrznutog runnera, uključujući sigurnosne brojače;
- reprodukcija ADR-065 izvještaja na seedu 70000;
- raspored opažanja i samostalnost modula (prije razdvajanja provjereno: početna opažanja su
  bit-identična opažanjima `TimedLineEnv` na 8 početaka);
- maske, budžet, determinizam i Gymnasium checker.

[Specifikacija](../research/DISPATCH_CONTROL_ENV.md).

**Granice.** Mjesto okupljanja i vođa ekipe su pretpostavke iz ADR-064. Opažanje ne sadrži
stanje ekipe. VALIDATION i TEST 2024 su zatvoreni. Zamrznuti moduli nisu mijenjani.

### ADR-065 addendum — review: izbor na granici, headroom na istom seedu, radno vrijeme `timed` ekipe, recorded 2026-12-07

Ovaj zapis ne mijenja odluku ni brojke ADR-065. Dopunjuje ih nalazima reviewa PR-ova #24–#29.
- **Izbor je pao na granici.** `dispatch` je ispao samo zbog donje granice M1 od −0,04 pp. Da
  je bila iznad nule, pravilo bi izabralo `dispatch` (headroom 63% od `timed`, prag 50%). Na
  uzorku faze B `timed` i `dispatch` zato nisu razdvojivi. Izbor `timed` slijedi iz unaprijed
  zapisanog pravila, a ne iz dokaza da je bolja platforma.
- **Headroom 12,8 pp je mjeren na istom seedu** na kojem je najbolji sektor izabran. To je
  gornja granica, a ne naučiv prostor. TASK-053 (ADR-068) na drugom seedu: najbolji B=1
  sektor 28,2% → 2,8%.
- **Prijedlog autora u ADR-063** („(c), zatim (a)“) više ne važi: ADR-065 je izabrao (b), uz
  obavezno usklađivanje iz (c). Varijanta (a) je danas alternativa B (`dispatch`, ADR-069).
- **Radno vrijeme `timed` ekipe.** Zamrznuti runner dodaje 2 minute rada u svakom podkoraku
  smjene, i dok ekipa čeka novo sidrenje ili nema gradive ćelije. Ušteđene minute potroši
  kasnije, ukupno najviše 12 h rada po smjeni. Dijagnostika u PR #25
  (`scripts/diagnose_timed_idle_carryover.py`, izvještaj
  `reports/synthetic/timed-idle-carryover-diagnostic-v1.json`) poredi to s varijantom u kojoj
  se neiskorištene minute gube, na istim požarima, seedovima i politikama:
  - prosjeci se gotovo ne mijenjaju (najviše +0,31 pp), ali pojedine epizode da, do 35 pp
    na većim požarima;
  - na uzorku faze B donja granica M1 za `timed` pada s +0,12 na −0,17 pp. S izgubljenim
    minutama ni `timed` ni `dispatch` ne bi bili prihvatljivi, pa bi pravilo ADR-064 zadržalo
    `instant`. Izbor `timed` zato stoji na dvije tijesne granice;
  - na 36 većih požara TASK-053 `downwind` B4−B1 ostaje pozitivan u obje varijante
    (+7,7 pp [+3,2; +13,0] naspram +7,4 pp [+3,1; +12,4]).
  Runner se ne mijenja, jer bi promjena tražila ponovno pokretanje faze B i TASK-053. Oba
  okruženja (ADR-066, ADR-069) ostaju bit-identična runneru; testovi u PR #25 pinuju ovo
  ponašanje.

### ADR-068 addendum — review: medijan rasta, slučaj osjetljivosti, prag na drugom seedu, recorded 2026-12-07

R1, njegov interval i odluka ADR-068 se ne mijenjaju. Ispravke činjenica iz reviewa (PR #29):
- Medijan no-op rasta 36 slučajeva je **1.366** ćelija, ne 1.465 (~12× faza B, ne ~13×).
  Skripta je uzimala gornji srednji element; ispravljena je, a commitovani izvještaj nije
  regenerisan i njegovo polje medijana još nosi 1.465.
- Slučaj s cross-seed B=1 −64% je `phaseb-71051-0` (alternativni no-op rast 516), ne slučaj
  s rastom ispod 100 ćelija. R1 bez njega, +12,7 pp [+6,0; +20,4], ostaje tačan.
- Prag od 500 ćelija važio je samo za originalni seed. Na drugom seedu 6 od 36 slučajeva raste
  manje, a `phaseb-71040-29` samo 5 ćelija. TASK-051 treba prag na svakom ocijenjenom seedu.
- `dispatch` dopuna traje ~216 s po slučaju na ponovljenom runu (prvi run ~192 s).
- Novo: `budget_response.spread_variant(case, salt, k)` daje isti požar s drugim
  determinističkim seedom širenja i odbija već potrošene soli (`TASK048-alt`, `TASK040`).

### ADR-069 addendum — ugovor `dispatch-line-v2`: historija linija, filter malih požara, spremnost za trening, accepted 2026-12-07

Dinamika i nagrada se ne mijenjaju; svi testovi reprodukcije ADR-065 i dalje prolaze bit za bit.
- **Opažanje v2, 74 vrijednosti** (10 globalnih + 8 × 8): dodane su izgrađene ćelije linije
  (globalno), te broj smjena i izgrađene ćelije po sektoru. Razlog: u TASK-053 (`dispatch`,
  opisno) najbolji plan za B=2 u 81% slučajeva koristi dva sektora, a geometrija sektora se
  računa ispred trenutnog fronta, pa bez historije opažanje ne vidi gdje je linija već građena. Smjena traje tačno
  jedan prozor od 12 h, pa je pripisivanje ćelija sektoru tačno; okruženje to provjerava u
  svakom koraku.
- **`min_noop_new_cells`** (podrazumijevano 0): premali slučajevi se odbijaju u konstruktoru,
  da nazivnik nagrade ne bude nekoliko ćelija.
- **Drugi seedovi širenja** ulaze kao novi slučajevi preko `budget_response.spread_variant`
  (ADR-068 dopuna); ugovor okruženja se zbog toga ne mijenja.
- **Nagrada ostaje `score_line_damage`, ne `ChargedLedger`,** da povrat bude bit-identičan
  izvještaju ADR-065. Provjere iz `ChargedLedger` (naplaćena šteta ne opada, linija ne nestaje)
  postoje i ovdje.
- **Spremnost za trening:** testovi za vektorizovan rollout (`SyncVectorEnv`) i MaskablePPO smoke
  (preskače se bez `sb3_contrib`, upisano u `tests/ci_expected_skips.txt`); 20 testova.
- **Samo `dispatch`:** opažanje namjerno ne sadrži položaj ni putovanje ekipe; mjesto
  okupljanja se izvlači tek pri slanju. Prethodna ekipa se oslobađa na početku sljedećeg
  koraka, pa `info["units_active"]` u trenutku odluke može biti 1. Sigurnost (bliski susreti,
  povlačenja, gubici) je samo u `info`, ne u nagradi; tretman u treningu bira preregistracija
  TASK-051. Svaki `reset` plaća i native no-op rollout; to je poznat trošak zamrznutog
  `_DispatchEnv`.
- **Brzina:** ~1,49 s po epizodi i ~0,39 s po odluci na većim požarima, oko 2,5× sporije od
  `timed`; 100.000 odluka je ~10,7 CPU-sati (mjerenje i mašina u specifikaciji).
- Šta preregistracija TASK-051 mora fiksirati: [checklista](../research/TASK_051_PREREG_CHECKLIST.md).

## ADR-070 — Platforma za studiju budžeta je `dispatch` (TASK-055); faza 3 iz ADR-030 zatvorena (2026-12-07)

**Status:** prihvaćeno, odluka tima (2026-12-07). PR-ovi #23, #24, #25, #29 i #28 su spojeni u
`main` po planu iz HANDOFF-a; PR #26 (`timed`) nije spojen i ostaje otvoren kao rezerva.

**Kontekst.** Dvije alternative za TASK-050 bile su spremne u istom ugovoru (v2, 74
vrijednosti): `TimedLineEnv` (ADR-066) i `DispatchLineEnv` (ADR-069). Pravilo ADR-064 je u fazi
B izabralo `timed` (ADR-065), ali na granici: `dispatch` je ispao za −0,04 pp donje granice M1,
a prihvatljivost `timed` zavisi od nezapisanog modela radnog vremena ekipe (dopuna ADR-065).

**Mjerenja** ([sva na jednom mjestu](../research/PLATFORM_CHOICE.md)). `timed` je jači na svim
mjernim osama:
- TASK-053 R1 +12,4 pp [+5,8; +20,0] naspram +6,6 pp [+2,2; +12,2] za `dispatch`; upareno
  +5,8 pp [+1,8; +10,4] za `timed`;
- headroom na B=4: 32,3 naspram 14,8 pp;
- brzina okruženja: 0,57 naspram 1,49 s po epizodi.

**Odluka.** Platforma za TASK-051 je `dispatch` (`dispatch-line-v2`), jer:
1. reaguje na budžet: donja granica R1 je +2,2 pp, iznad nule;
2. mnogo je realniji model intervencije: ekipa putuje, kopa brzinom goriva, povlači se i ima
   mjerljive sigurnosne događaje; isti model treba i za stvarne početke (TASK-052).

Mjerna prednost `timed` je stvarna i ostaje zapisana; dolazi iz pojednostavljenja (linija bez
putovanja i povlačenja).

**Šta ovo zamjenjuje.**
- Izbor platforme iz ADR-065 i zaključak ADR-067/068 „TASK-051 ostaje na `timed`“. Brojke tih
  ADR-ova se ne mijenjaju. Historijski tekst u zamrznutom planu TASK-053 i u izlazu
  `budget_response.py` ostaje kao zapis tadašnjeg pravila.
- Faza 3 iz ADR-030 §7 (ponovni trening na sintetičkom CA) se zatvara; zamjenjuje je TASK-051
  na ovoj platformi, s vlastitom preregistracijom.

**Posljedice za TASK-051.**
- Slabiji signal: plan mora imati dovoljan uzorak i seedove.
- Računanje je ~2,5× skuplje od `timed`: 100.000 odluka ≈ 10,7 CPU-sati, bez učenika.
- Sigurnost nije u nagradi; plan mora zapisati kako se tretira (checklista §7).
- Stavka checkliste o modelu radnog vremena `timed` ekipe se ne primjenjuje.

**Numeracija.** ADR-066 nije na `main`-u (rupa); trag su PR #26 i grana
`f/task-050-timed-env`. VALIDATION i TEST 2024 ostaju zatvoreni.

## ADR-071 — TASK-051: prijedlog plana učenja i fine-tuninga po budžetu na `dispatch` platformi (predloženo, 2026-12-07)

**Status:** predloženo. Plan nije zamrznut; nijedan trening ni ocjena nisu pokrenuti. Freeze
(JSON u `configs/frozen/` i zaseban ADR) dolazi poslije timing pilota i odobrenja tima.

**Prijedlog** ([plan](../research/TASK_051_PLAN.md)):
- **C1:** osnovni MaskablePPO (B=2) naspram `downwind` i najboljeg fiksnog sektora izabranog
  samo na trening požarima.
- **C2:** fine-tune na B ∈ {1, 4} naspram iste osnove bez fine-tuninga i naspram kontrole iste
  dužine na B=2 (ADR-030 §4). „Pomaže“ samo ako prođu oba poređenja.
- **C3:** sigurnost kao uslov neinferiornosti prema `downwind` (ADR-030 §5); nagrada se ne
  mijenja.
- 6 primarnih testova, upareni sign-flip po požarima, Holm; dvonivojski bootstrap; prag
  ≥ 1 pp i donja granica > 0; uvijek medijan i broj +/−/0.
- Uzorak: novi seedovi 72000–72199 (trening) i 73000–73099 (ocjena), `make_large_case`,
  `spread_variant` sa solima `TASK051-train` i `TASK051-eval`, prag 500 ćelija na svakoj
  varijanti.
- 10 seedova treninga; predložene dužine 20.000 i 5.000 odluka, ~47 CPU-sati bez učenika.

**Provjereno prije plana.** MaskablePPO radi na Windowsu (`requirements/rl-windows-py311.freeze.txt`,
smoke test na `DispatchLineEnv` prolazi), pa trening ne zavisi od macOS računara.

**Otvoreno za tim:** dužine treninga i gornja granica računanja, prag neinferiornosti za
bliske susrete.

## ADR-072 — TASK-051: plan zamrznut prije treninga (2026-12-08)

**Status:** prihvaćeno kao plan, prije ijednog treninga i ishoda. Korisnik je 2026-12-07
odobrio vrijednosti iz ADR-071: 20.000 i 5.000 odluka, prag od 0,25 bliskih susreta po epizodi.
Poslije timing pilota 2026-12-08 je izabrao da se ide po planu sa svim dijelovima (~35 h).
Granica računanja je zato podignuta s 30 na 40 h. ADR-071 je ovim prihvaćen.

**Zamrznuto** ([zapis](../../configs/frozen/task-051-budget-learning-v1.json), sha256
`ef29c0bf…`; [plan](../research/TASK_051_PLAN.md)):
- **Ciljevi i testovi:** C1, C2, C2k i C3 kao u ADR-071; 6 primarnih testova, upareni sign-flip
  po požarima, Holm, dvonivojski bootstrap. „Pomaže“ znači: p < 0,05 poslije Holma, prosjek
  ≥ 1 pp i donja granica > 0. Fine-tuning pomaže na B samo ako prođu oba poređenja (s osnovom
  i s kontrolom) i sigurnosni uslov.
- **Uzorak:** požari 72000–72199 (trening) i 73000–73099 (ocjena), soli `TASK051-train` i
  `TASK051-eval`, prag 500 ćelija na svakoj varijanti, bez zamjene isključenih.
- **Učenik:** MaskablePPO 64×64 s postavkama `common_control_rl.PPO_SETTINGS`, seedovi učenika
  0–9, osnova na B=2, fine-tune na B=1 i B=4, kontrola na B=2.
- **Oracle** na požarima za ocjenu je samo gornja granica.

**Pilot (samo vrijeme).** Seedovi 72990–72992, posebne soli; ishodi su odbačeni u radnicima.
Kad 3 radnika rade istovremeno: trening 0,73 s po odluci, ocjena 2,7 s po epizodi, oracle
442 s po požaru. Prvi pilot se preklopio s drugim lokalnim poslovima i odbačen je. Procjena:
~106 radnih sati, ~35 h na 3 radnika.

**Promjene prema ADR-071, prije ishoda:**
- **Checkpointi:** MaskablePPO `.zip` sa sha256 umjesto `save_policy_arrays` (`.npz`). Zip čuva
  stanje optimizatora potrebno za nastavak treninga. `load_policy_arrays` pravi model s
  opažanjem od 536 vrijednosti, a `dispatch` ih ima 74.
- **Rano gašenje požara:** kad se požar ugasi prije 36 h, `DispatchLineEnv.policy_view()` nema
  sat odluke. Skriptovana pravila tada vraćaju no-op, kao zamrznuti runner
  (`ca_phase_b._run_dispatch` prestaje pitati). Paritet je testiran na B ∈ {1, 2, 4}.
  Okruženje na `main`-u nije mijenjano.
- **No-op referenca:** dijeli se po listi slučajeva unutar procesa. Rezultat je isti kao sa
  svježim okruženjem (test), a prag se provjerava jednako.
- **Raspored poslova:** posao je podijeljen na osnovu, fine-tune/kontrolu, ocjenu, pravila i
  oracle; svaki posao kreće kad mu je checkpoint gotov i odmah se upisuje, pa se prekinut run
  nastavlja.

**Zatvoreno.** FEDS slučajevi, VALIDATION, TEST 2024 i merge.

### ADR-072 dopuna — review prije treninga i provjera učenja (2026-12-08)

**Status:** prihvaćeno prije ijednog treninga runa i prije ijednog ishoda. Zamrznuti zapis
(`ef29c0bf…`), uzorak, ciljevi, testovi i pragovi se ne mijenjaju.

**Zašto.** Review prije runa od ~35 h je našao:
- **Rizik da PPO ne uči.** `PPO_SETTINGS` (lr 1e-4, clip 0,1, ent 0,001, 2 epohe, batch 16, zajednički
  grad-clip 0,5) su iste postavke s kojima arhivski piloti (ADR-052, ADR-054, ADR-056) nisu
  pokazali učenje: entropija 99,98–99,99% uniformne, aktor dobija mali dio koraka zbog
  zajedničkog clipa. Ovdje je 10× više koraka i druga skala nagrade, ali učenje nije izmjereno.
- **Bug u reproducibilnosti.** Za učitani model `train()` je zvao `set_random_seed` prije
  `set_env`; SB3 tada ne seeda novo okruženje, pa fine-tune i kontrola uzorkuju požare iz OS
  entropije. Test sada traži isti `policy_digest` za dva ista fine-tunea.
- **Bez dijagnostike.** Run nije bilježio entropiju, KL ni krivu povrata, pa se negativan C1/C2
  ne bi mogao razlikovati od agenta koji nije učio.

**Promjene koda (bez promjene numerike osnove i pravila):**
- `train()`: prvo `set_env`, pa `set_random_seed` (mijenja samo fine-tune i kontrolu, koji još
  nisu trenirani);
- SB3 CSV logger po poslu u `<out>/logs/<posao>/progress.csv`;
- runner opcija `--only`: pokreće imenovane poslove zamrznutog plana, bez analize; puni run ih
  kasnije preskače.

**Provjera učenja (prije punog runa).** Pokreću se pravi poslovi `base-0`, `base-1` i `base-2`
zamrznutog plana u `.local/task-051/run-1`. Zatim se, **samo na TRAIN požarima** (prvih 60
trening slučajeva iz `sample.pkl`, B=2), mjeri:
- normalizovana entropija politike nad legalnim akcijama na početnom opažanju
  (H / ln(broj legalnih akcija)), prosjek preko slučajeva;
- saved fraction determinističke politike, naspram uniformnog slučajnog legalnog izbora (prosjek
  5 seedova 0–4), `downwind` i najboljeg fiksnog sektora (in-sample, opisno).

**Kriterij PROLAZI:** najmanje 2 od 3 seeda imaju srednju normalizovanu entropiju ≤ 0,85
**i** prosječan saved veći od uniformnog slučajnog izbora. Opisno se prijavljuju i kriva povrata,
KL, clip_fraction i explained_variance iz `progress.csv`.
- **PROLAZI:** puni run se nastavlja istom komandom; `base-0..2` se ne ponavljaju.
- **NE PROLAZI:** run-1 se ne koristi. Prije bilo čega novog dolaze ADR-073 i config v2 s
  postavkama za učenje od nule, pa ponovna provjera.

Eval požari 73000–73099 se grade u `sample.pkl` (dio zamrznutog uzorka), ali se na njima ne
pokreće nijedna politika ni pravilo. Provjera ne vidi nijedan ishod za ocjenu.

### ADR-072 dopuna — rezultat provjere učenja: FAIL; puni run se ne pokreće (2026-12-08)

Pravi poslovi `base-0..2` zamrznutog plana (20.000 odluka na B=2, ~3,1 h svaki), ocijenjeni po
kriteriju upisanom prije pokretanja. Mjereno je samo na prvih 60 TRAIN slučajeva, na B=2;
nijedan eval požar nije korišten. [Izvještaj](../../reports/synthetic/task-051-learncheck-v1.json).

| Politika | Saved (in-sample) | Normalizovana entropija |
|---|---:|---:|
| `base-0` | 2,25% | 0,975 |
| `base-1` | 2,80% | 0,977 |
| `base-2` | 2,32% | 0,926 |
| uniformni slučajni (5 seedova) | 2,60% | 1 |
| `downwind` | 3,33% | — |
| najbolji fiksni in-sample (`sector4`) | 5,02% | — |

- **Kriterij:** 0 od 3 seeda prolazi (traži entropiju ≤ 0,85 i saved iznad uniformnog). Ishod
  je **FAIL**.
- **Optimizer se jedva pomjera.** `approx_kl` je ~5·10⁻⁷ po ažuriranju, a `clip_fraction` je 0
  tokom svih 1.250 ažuriranja. Korak politike je zato redovima veličine manji od onoga što clip
  0,1 dozvoljava. Isti obrazac su imali ADR-052 i ADR-056.
- **Kritičar ne prati povrat.** `explained_variance` je jako negativan, a povrati su mali
  (~0,02).
- **Signal postoji:** najbolji fiksni sektor in-sample je ~2,4 pp iznad slučajnog izbora i
  ~1,7 pp iznad `downwind`.

**Posljedica (po ovoj dopuni):** run-1 se ne nastavlja i njegove osnove se ne koriste za
TASK-051. Prije novog runa dolaze ADR-073 i config v2 s postavkama za učenje od nule, pa ponovna
provjera. Eval požari i ishodi ostaju netaknuti.

## ADR-073 — TASK-051: podešavanje učenika poslije neuspjele provjere učenja (2026-12-08)

**Status:** prihvaćeno prije ijednog treninga kandidata, odluka korisnika 2026-12-08.

**Kontekst.** Provjera učenja iz dopune ADR-072 nije prošla: 0 od 3 seeda,
`approx_kl` ~5·10⁻⁷, `clip_fraction` 0. Uzorak, okruženje, nagrada, mreža 64×64, gamma 1,
dužine (20.000 i 5.000 odluka), ciljevi, testovi i pragovi ostaju kao u ADR-072. Mijenjaju se samo
postavke optimizera za učenje od nule.

**Kandidati** (`budget_learning.TUNE_CANDIDATES`). Zajedničko: `n_epochs` 10, `clip_range` 0,2,
`target_kl` bez granice, `vf_coef` 0,5, `max_grad_norm` 0,5, gamma i `gae_lambda` 1.

| Kandidat | `learning_rate` | `n_steps` / `batch_size` | `ent_coef` |
|---|---:|---:|---:|
| K1 | 3e-4 | 128 / 32 | 0,01 |
| K2 | 1e-3 | 128 / 32 | 0,01 |
| K3 | 3e-4 | 256 / 64 | 0 |

**Postupak:**
- **Trening:** svaki kandidat jednom, seed učenika 100 (izvan seedova studije 0–9), 20.000
  odluka na B=2, na zamrznutom train dijelu uzorka iz run-1 (`scripts/task051_tune.py`).
- **Izbor:** samo na train slučajevima 60–119; provjera učenja koristi 0–59.
  `task051_learncheck.py --select` mjeri isto kao provjera: normalizovanu entropiju na početnom
  opažanju i saved determinističke politike, naspram uniformnog slučajnog izbora (5 seedova).
- **Pravilo** (`choose_learner`): od kandidata sa srednjom normalizovanom entropijom ≤ 0,85
  **i** saved iznad slučajnog izbora bira se najveći saved. Kod jednakih odlučuje manja
  entropija, pa ime. Ako nijedan ne prolazi, ishod je NONE.

**Posljedice:**
- **NONE:** stati. PPO na ovoj platformi ni uz podešavanje ne uči u 20.000 odluka. Zapisuje se
  negativan nalaz, a korisnik odlučuje dalje.
- **Izabran Kx:**
  - config v2 (`task-051-budget-learning-v2.json`) jednak je v1 osim `learner.settings` = Kx i
    `adr` = ADR-073; runner prihvata samo te testirane postavke;
  - ponovna provjera učenja ide u novi direktorij run-2 sa seedovima 0–2, uz nepromijenjen
    kriterij (slučajevi 0–59), na istom uzorku;
  - ako prođe, puni run se nastavlja u run-2; ako ne prođe, stati.

Eval požari 73000–73099 se ni u jednom koraku ne koriste.

### ADR-073 dopuna — rezultat podešavanja: NONE; TASK-051 staje do odluke korisnika (2026-12-09)

Sva tri kandidata su trenirana po ADR-073 (seed 100, 20.000 odluka na B=2, ~3,4 h svaki,
checkpointi `7930d103…`, `ed491f24…`, `a83d75bd…`). Izbor je rađen na TRAIN slučajevima
60–119, na B=2. [Izvještaj](../../reports/synthetic/task-051-tuning-v1.json).

| Politika | Saved | Normalizovana entropija | Povrat u treningu (prvih → zadnjih 10%) |
|---|---:|---:|---:|
| K1 | 2,43% | 0,22 | 2,14% → 3,43% |
| K2 | 2,63% | 0,60 | 2,37% → 2,96% |
| K3 | 2,37% | 0,29 | 1,97% → 3,90% |
| uniformni slučajni (5 seedova) | 3,07% (raspon 1,46–5,65%) | 1 | — |
| `downwind` | 3,01% | — | — |
| najbolji fiksni na 60–119 (`sector3`) | 3,86% | — | — |

- **Pravilo:** sva tri kandidata imaju entropiju ≤ 0,85, ali nijedan deterministički ne spašava
  više od slučajnog izbora. Ishod je **NONE**. Config v2 i run-2 se ne prave, i nema punog runa.
- **Optimizer sada radi:** KL je 0,003–0,018, clip_fraction 0,02–0,15, entropija pada s ~1 na
  0,22–0,60, a stohastički povrat u treningu raste za 0,6–1,9 pp. Politika se mijenja, ali to ne
  prelazi u bolju determinističku odluku.
- **Signal na B=2 je slab i ne prenosi se.** Najbolji fiksni sektor na slučajevima 0–59 je
  `sector4` (5,0%), a na 60–119 je `sector3` (3,9%), dok `sector4` tamo daje 2,4%. Uniformni
  izbor varira 1,5–5,7% između 5 seedova na istih 60 slučajeva. Razlike između politika su reda
  šuma. Isto je opaženo u TASK-053 (najbolji B=1 sektor 28,2% → 2,8% na drugom seedu).

**Status TASK-051:** pitanje „da li fine-tuning pomaže“ ne može se dobro postaviti dok osnovni
agent nije bolji od slučajnog izbora. Sljedeći korak bira korisnik. Eval požari 73000–73099 nisu
korišteni ni u jednom koraku.

## ADR-074 — Provjera signala prije novog treninga: da li u postavci ima šta da se nauči (2026-12-09)

**Status:** prihvaćeno prije ijednog mjerenja na postavkama S1 i S2 (odluka korisnika 2026-12-09).
S0 je trenutna postavka; njena dijagnoza je
[TASK_051_DIAGNOSIS](../research/TASK_051_DIAGNOSIS.md).

**Kontekst.** Na zamrznutoj postavci ekipe grade ~4 ćelije linije po epizodi, a najbolji izbor
zavisi od neopaženog seeda širenja. Prije bilo kakvog novog treninga mjeri se, bez učenja, da li
postavka ima naučiv signal.

**Postavke** (`scripts/task051_signal_check.py`, `DispatchLineEnv` opcije):
- **S0:** ručna ekipa, standoff 4 (zamrznuta; referenca);
- **S1:** buldožer, standoff 4;
- **S2:** buldožer, standoff 7.

Ostalo ostaje isto: CA, vrijeme, gorivo, pravila sigurnosti, nagrada i odluke u 0/12/24/36 h.
U svim postavkama opažanje dobija trend vatre (`trend_features`, `dispatch-line-v3`). Buldožer je
nativni tip jedinice s NWCG brzinama.

**Mjerenje:**
- **Uzorak:** zamrznuti train dio uzorka (run-1), slučajevi 0–119 (39 požara). Eval požari se ne
  koriste.
- **Pravila:** svih 9, na B ∈ {1, 2, 4}.
- **Tablica druge odluke na B=2:** prva ekipa po `downwind` u 0 h, zatim svaka od 9 akcija u
  12 h, uz opažanje u 12 h.

**Kriteriji** (`signal_check.py`, testirano na sintetičkim tablicama):
- **U1 (uticaj):** medijan najboljeg pravila po slučaju na B=2 ≥ 5% **i** udio slučajeva gdje ni
  najbolje pravilo ne spasi 1% ≤ 25%.
- **U2 (naučivost):** izbor iz opažanja (kNN k=10 ili ridge α=10, oba bez požara slučaja) minus
  najbolja fiksna opcija izabrana na drugim požarima ≥ 1 pp, uz donju granicu 95% intervala po
  požarima > 0. Mjeri se za prvu odluku (opažanje u 0 h) ili drugu (opažanje u 12 h s trendom);
  dovoljna je jedna.
- **U3 (budžet):** samo se prijavljuje, bez praga: na B=4 pravilo izabrano za B=4 minus pravilo
  izabrano za B=2.
- **Postavka prolazi** ako prođu U1 i U2.

**Izbor:** od postavki koje prolaze bira se ona s najvećom donjom granicom intervala U2. Kod
jednakih odlučuje bliža zamrznutoj (S0, pa S1, pa S2).

**Posljedice:**
- **CHOSEN:**
  - prije provjere učenja dolazi ADR-075: config v2 s izabranom postavkom, učenik K1 iz ADR-073
    (lr 3e-4, n_steps 128, batch 32, 10 epoha; jedini kandidat koji se stabilno pomjerao i
    konvergirao), i kriterij provjere učenja na 120 trening slučajeva naspram najboljeg fiksnog
    pravila izabranog na ostalim trening slučajevima;
  - provjeru učenja pokreće korisnik iz svog terminala.
- **NONE:** TASK-051 se zaključuje negativnim nalazom; novi trening se ne pokreće.

Probane postavke i svi brojevi prijavljuju se bez obzira na ishod.

### ADR-074 dopuna — rezultat provjere signala: S1 i S2 prolaze; izbor S2 (2026-12-09)

[Izvještaj](../../reports/synthetic/task-051-signal-check-v1.json). Mjereno na 120 TRAIN
slučajeva (39 požara); eval požari nisu korišteni.

| | S0 ručna, 4 | S1 buldožer, 4 | S2 buldožer, 7 |
|---|---:|---:|---:|
| U1 medijan najboljeg pravila (B=2) | 4,2% | 29,2% | 26,8% |
| U1 udio < 1% | 0,28 | 0,04 | 0,03 |
| U2 prva odluka (kNN / ridge) | +0,6 / −0,2 pp | +1,6 / +0,4 pp | +0,7 / +0,3 pp |
| U2 druga odluka, kNN [95% CI] | +0,6 pp | +3,0 [+0,2; +6,1] | +3,0 [+1,2; +5,1] |
| U2 druga odluka, ridge [95% CI] | −0,5 pp | +2,9 [+0,4; +5,9] | +2,0 [+0,9; +3,2] |
| U3 (B=4 pravilo − B=2 pravilo na B=4) | −0,5 pp | 0 | 0 |
| prolazi | ne | da | da |

- **Izbor po pravilu:** S2, jer je najveća donja granica U2 +1,2 pp (S1 +0,2 pp).
- **Ono što se može naučiti** je druga odluka u 12 h: kuda poslati drugu jedinicu kad se vidi
  kuda je vatra krenula. Prva odluka u 0 h nema naučiv kontekst.
- **U3 je 0:** isto fiksno pravilo (`downwind`) je najbolje na B=2 i B=4. Iz fiksnih pravila nema
  dokaza da budžet mijenja najbolji izbor, pa je očekivanje za C2 (fine-tune po B) slabo. Pitanje
  ostaje u planu jer je to pitanje profesora; negativan C2 je validan ishod.

## ADR-075 — TASK-051 v2: postavka S2, učenik K1, provjera učenja v2 prije punog runa (2026-12-09)

**Status:** prihvaćeno prije ijednog v2 treninga. Zapis:
[`configs/frozen/task-051-budget-learning-v2.json`](../../configs/frozen/task-051-budget-learning-v2.json).

**Šta se mijenja u odnosu na ADR-072:**
- **Okruženje:** `crew="dozer"`, `standoff=7`, `trend_features=True` (`dispatch-line-v3`, 82
  vrijednosti).
- **Učenik:** K1 iz ADR-073 (lr 3e-4, n_steps 128, batch 32, 10 epoha, clip 0,2, ent 0,01). K1 je
  izabran prije provjere signala: stabilno se pomjerao i konvergirao. K2 je bio najnemirniji, a
  K3 je bez entropije.
- **Oracle se ne pokreće:** ADR-067 oracle simulira samo zamrznutu ručnu postavku. Ostaje samo
  sekundarna gornja granica preko svih fiksnih pravila.

Ciljevi C1–C3, testovi, pragovi, uzorak, seedovi, dužine (20.000 i 5.000 odluka) i statistika
ostaju kao u ADR-072. Uzorak je isti; fajlovi uzorka iz run-1 se kopiraju jer ne zavise od
postavke.

**Provjera učenja v2** (prije punog runa, u novom direktoriju run-2):
- **Poslovi:** `base-0`, `base-1`, `base-2` zamrznutog v2 plana.
- **Ocjena:** na TRAIN slučajevima 0–119, na B=2.
- **Kriterij:** najmanje 2 od 3 seeda imaju srednju normalizovanu entropiju prve odluke ≤ 0,85 **i**
  deterministički saved ≥ vrijednost najboljeg fiksnog pravila izabranog na TRAIN slučajevima
  120–375. To je pravilo izabrano van ocjenjivanih slučajeva, pa poređenje nije šum jednog
  podskupa.
- **PASS:** puni run se nastavlja u run-2 istom komandom.
- **FAIL:** stati i zapisati.

### ADR-075 dopuna — provjera učenja v2: FAIL (1 od 3); agent uči, ali je na nivou `downwind` (2026-12-09)

[Izvještaj](../../reports/synthetic/task-051-learncheck-v2.json). Postavka S2, učenik K1, 20.000
odluka; ocjena na TRAIN slučajevima 0–119 na B=2. Fiksno pravilo je izabrano na TRAIN
slučajevima 120–375: `downwind`, čija je vrijednost na 0–119 13,97%.

| Politika | Saved | Entropija | − `downwind` | − slučajni |
|---|---:|---:|---:|---:|
| base-0 | 14,04% | 0,08 | +0,06 pp | +6,6 pp |
| base-1 | 13,64% | 0,22 | −0,34 pp | +6,2 pp |
| base-2 | 13,17% | 0,07 | −0,81 pp | +5,7 pp |
| slučajni (5 seedova) | 7,44% | 1 | — | — |

- **Kriterij** (entropija ≤ 0,85 i saved ≥ pravilo izabrano drugdje): prolazi samo base-0, pa je
  ishod **FAIL**.
- **Za razliku od v1, agent uči:** ~6 pp iznad slučajnog izbora, povrat u treningu raste s 6–8% na
  12–13%, a politika je izoštrena (entropija 0,07–0,22).
- **Ostaje na nivou najboljeg fiksnog pravila:** dodatak od +2–3 pp iz provjere signala (druga
  odluka u 12 h prema trendu vatre) PPO u 20.000 odluka nije uhvatio. Provjera signala je mjerila
  sa potpunim tablicama svih akcija po slučaju; PPO vidi samo ishod akcije koju je probao.

**Posljedica po ADR-075:** puni run se ne pokreće bez nove odluke korisnika.

## ADR-076 — TASK-051 v3: duže istraživanje i trening, da agent nadmaši `downwind` (2026-12-09)

**Status:** prihvaćeno prije ijednog v3 treninga, odluka korisnika 2026-12-09 („moramo nadmašiti
`downwind`“). Zapis:
[`configs/frozen/task-051-budget-learning-v3.json`](../../configs/frozen/task-051-budget-learning-v3.json).
Tačka povratka na v2: [TASK_051_RESTORE_V2](../research/TASK_051_RESTORE_V2.md), tag
`task051-v2-downwind-level`.

**Kontekst.** U v2 agent uči (+6 pp iznad slučajnog izbora), ali stane na nivou `downwind`. Provjera
signala pokazuje +2–3 pp u drugoj odluci (12 h). Agent je prerano prestao istraživati
(entropija 0,07–0,22), a 20.000 odluka je malo za signal koji se vidi samo u jednoj od četiri
odluke.

**Promjene prema v2:**
- **Učenik K1e** = K1 s `ent_coef` 0,03 umjesto 0,01; ostale postavke su iste.
- **Osnova:** 60.000 odluka umjesto 20.000. Fine-tune i kontrola ostaju 5.000.
- **Checkpoint svakih 10.240 odluka** (`train_chunked`). Bez prekida trening je bit-identičan
  jednom pozivu `learn`; prekinut posao se nastavlja od zadnjeg checkpointa. Nastavak nije
  bit-identičan, pa se svaki nastavak bilježi u logu (`progress-resumed-at-N`).

Okruženje, uzorak, ciljevi, testovi i pragovi ostaju kao u ADR-075.

**Provjera učenja v3:** isti kriterij kao ADR-075 (`base-0..2`, TRAIN 0–119, B=2; najmanje 2 od 3
seeda imaju entropiju ≤ 0,85 i saved ≥ pravilo izabrano na TRAIN 120–375), u novom direktoriju
run-3. Opisno se prijavljuje i razlika prema v2 agentima.

**Ako provjera ne uspije** (zapisano prije runa):
1. v3 se ne koristi; zapisuje se rezultat i razlika prema v2.
2. Vraćamo se na v2 po [tački povratka](../research/TASK_051_RESTORE_V2.md).
3. Korisnik bira dalje, a svaka opcija ide u novi ADR:
   - (a) puni run v2 za pitanje profesora o fine-tuningu (C2) s kompetentnim osnovnim agentom;
     C1 se očekuje „nije pokazano“;
   - (b) učenik koji koristi tablice svih akcija (action-value iz ADR-059, na provjeri signala
     +2 pp iznad najboljeg fiksnog), kao pokušaj da naučena politika nadmaši pravilo;
   - (c) zaključak TASK-051 s nalazom: RL dostiže najbolje jednostavno pravilo, ali ga u
     razumnom računanju ne nadmašuje.

**Računanje:** provjera ~10 h. Ako prođe, puni run poslije nje ~33–35 h. Sve ide u korisnikovom
terminalu, s najviše 3 radnika.

### ADR-076 dopuna — provjera učenja v3: PASS (3 od 3); agent nadmašuje `downwind` (2026-12-10)

[Izvještaj](../../reports/synthetic/task-051-learncheck-v3.json). Postavka S2, učenik K1e, 60.000
odluka, bez nastavka od checkpointa (~9 h po osnovi); ocjena na TRAIN slučajevima 0–119 na B=2.
Fiksno pravilo je izabrano na TRAIN slučajevima 120–375: `downwind`, s vrijednošću 13,97%.

| Politika | Saved | − `downwind` | − slučajni | Entropija | v2 isti seed |
|---|---:|---:|---:|---:|---:|
| base-0 | 15,74% | **+1,77 pp** | +8,3 pp | 0,28 | 14,04% |
| base-1 | 15,62% | **+1,65 pp** | +8,2 pp | 0,36 | 13,64% |
| base-2 | 15,61% | **+1,64 pp** | +8,2 pp | 0,29 | 13,17% |
| slučajni | 7,44% | — | — | 1 | — |

- **Ishod:** sva tri seeda prolaze kriterij ADR-075/076, pa je **PASS**. Razlika prema `downwind` je
  ujednačena između seedova (+1,6 do +1,8 pp) i blizu dobitka koji je provjera signala našla za
  drugu odluku (+2–3 pp).
- **Ograda:** slučajevi 0–119 su trening požari, pa ih je agent vidio u treningu; pravilo je
  izabrano van njih. Pošteni test generalizacije je C1 na eval požarima 73000–73099 u punom runu.

**Posljedica po ADR-076:** puni run v3 se nastavlja u run-3 istom komandom bez `--only`;
`base-0..2` se ne ponavljaju. Tačka povratka:
[TASK_051_RESTORE_V2](../research/TASK_051_RESTORE_V2.md) (v2) i tag `task051-v3-beats-downwind`
(v3, kopija u `.local/backups/task-051-v3-beats-downwind/`).

## ADR-077 — TASK-051 v3 rezultat: nijedan primarni test ne pokazuje korist; sigurnost je neinferiorna (2026-12-12)

**Status:** rezultat, mehanički po pravilu iz ADR-072 (pragovi), za plan v3 (ADR-076). Puni run
je završen 2026-12-11: 164/164 poslova, config `555d11c8…`, kod `298b6c87`.
[Izvještaj](../../reports/synthetic/task-051-budget-learning-v1.json). Ocjena je rađena na **eval
požarima 73000–73099** (65 požara, 95 slučajeva), koje nijedan raniji korak nije koristio.
Najbolje fiksno pravilo, izabrano na trening požarima, je `downwind` na svim B.

| Test | Prosjek | Medijan | 95% CI | Holm p | +/−/0 požara | Pomaže |
|---|---:|---:|---|---:|---|:---:|
| C1 osnova − `downwind`, B=2 | −1,65 pp | +0,37 pp | [−4,80; +1,16] | 1,00 | 31/25/0 | ne |
| C1 osnova − najbolji fiksni, B=2 | −1,65 pp | +0,37 pp | [−4,80; +1,16] | 1,00 | 31/25/0 | ne |
| C2 ft1 − osnova, B=1 | +0,10 pp | −0,03 pp | [−1,38; +1,55] | 1,00 | 18/29/9 | ne |
| C2 ft4 − osnova, B=4 | +0,38 pp | −0,07 pp | [−0,84; +1,77] | 1,00 | 25/30/1 | ne |
| C2k ft1 − kontrola, B=1 | +0,58 pp | 0,00 pp | [−0,71; +1,82] | 1,00 | 26/26/4 | ne |
| C2k ft4 − kontrola, B=4 | +0,95 pp | +0,35 pp | [−0,58; +2,56] | 0,37 | 31/25/0 | ne |

- **C1:** osnova ne nadmašuje `downwind` na novim požarima: 11,57% naspram 13,22% na B=2. Na više
  požara je bolja (31 naspram 25, medijan +0,37 pp), ali na dijelu požara gubi mnogo, pa je
  prosjek negativan i kod svih 10 seedova. Na B=4 je osnova 14,01% naspram 13,82% za `downwind`
  (sekundarno), a na B=1 8,60% naspram 9,95%.
- **C2 / C2k:** fine-tuning za B=1 i B=4 nije pokazan. Najbliži je ft4 − kontrola na B=4,
  +0,95 pp (sirovi p 0,06, Holm 0,37), ispod praga.
- **C3:** sigurnost je neinferiorna za osnovu, ft1 i ft4; nijedna jedinica nije izgubljena, a
  bliskih susreta je ~0,03–0,05 više po epizodi (gornja granica ≤ 0,15 < 0,25).
- **Generalizacija:** prednost +1,6 do +1,8 pp iz provjere učenja (trening požari 0–119, ADR-076
  dopuna) se **nije prenijela** na nove požare. Pošteni test je ovaj; provjera učenja je bila
  in-sample, što je bilo zapisano kao ograda.

**Zaključak TASK-051 (simulator, buldožeri, postavka S2):** na novim požarima PPO agent dostiže
nivo najboljeg jednostavnog pravila (gubi ~1,6 pp u prosjeku, ali je bolji na više od pola
požara). Pouzdano ga ne nadmašuje, a fine-tuning po budžetu ne pokazuje korist. Sigurnost je
jednaka pravilu. Svi pokušaji (v1, podešavanje, v2, v3) su u ADR-072–076; s ručnim ekipama
naučivog signala nema ([dijagnoza](../research/TASK_051_DIAGNOSIS.md)). Rezultat nije fizička
validacija ni dokaz o stvarnom gašenju. TEST 2024 i VALIDATION ostaju zatvoreni.

## ADR-078 — Plan poslije TASK-051: hibrid A, dotrening B, sinteza, pa stvarni podaci; novi test skupovi od 187 požara (2026-12-12)

**Status:** prihvaćeno, odluka korisnika i tima 2026-12-12. Detalji:
[ROADMAP_AFTER_TASK051](../research/ROADMAP_AFTER_TASK051.md); historija:
[TASK_051_HISTORY](../research/TASK_051_HISTORY.md).

**Kontekst.**
- ADR-077: na 65 eval požara nijedan primarni test ne prolazi.
- Analiza gubitaka ([TASK_051_LOSS_ANALYSIS](../research/TASK_051_LOSS_ANALYSIS.md)): agent u 75%
  slučajeva mijenja prvu odluku, za koju ADR-074 pokazuje da nema naučivu prednost; gubitak nose
  rijetki požari na kojima `downwind` pogađa tačno.
- Na B=4 agent je opisno barem jednako dobar (+0,19 pp, p 0,88).
- PR-ovi #30, #31 i #32 ostaju otvoreni.

**Odluka:**
1. **Redoslijed faza:**
   - 1: preregistracija A i B i test skup T2;
   - 2a: hibrid A bez treninga;
   - 2b: dotrening B postojećih v3 modela;
   - 3: sinteza (TASK-009);
   - 4: stvarni TRAIN požari (TASK-052);
   - 5: VALIDATION jednom;
   - 6: TEST 2024 na kraju.
   Svaka faza ima uslov prelaska; faza koja ne ispuni uslov zaustavlja tok dok tim ne odluči.
2. **Novi sintetički test skupovi imaju 187 požara:** prvih 187 prihvaćenih po istom filteru,
   iz neiskorištenog opsega (T2 od seeda 74000, sol `TASK057-test2`; T3 od seeda 75000, sol
   `TASK057-test3`), sa 2 varijante širenja. Stari test (73000–73099) je iskorišten.
3. **Sintetički test je vjerodostojan za tvrdnje o simulatoru**, jer je isti generator i ista
   populacija, uz nove seedove, plan unaprijed i jedno gledanje po skupu. Za stvarni svijet važe
   samo FEDS VALIDATION i TEST 2024.
4. **A i B se preregistruju zajedno** (ADR-079) prije ijedne ocjene na T2. Ako se B mijenja
   poslije rezultata A, ide na T3.
5. **Mjera i pragovi** se biraju u ADR-079 prije podataka. Robusnije mjere (medijan, broj pobjeda)
   smiju biti primarne samo ako su tamo zapisane. Poslije rezultata se mjera ne mijenja i požari
   se ne izbacuju (ADR-077 ostaje kakav jeste).
6. **Git:** novi rad je u grani `f/task-057-roadmap` (PR složen na #32), dalje u granama složenim
   na nju. Nikad squash; merge radi Harun.

**Nije promijenjeno:** ADR-077 i svi raniji rezultati. VALIDATION i TEST 2024 ostaju zatvoreni.

### ADR-078 dopuna — seedovi za T2/T3 (2026-12-12)

- **Opseg:** seedovi 74000–74001 su već korišteni u jediničnim testovima (`small_cases`, mapa 64×64,
  sol `TASK051-test`). Da test skup bude nedvosmisleno nov, **T2 počinje od seeda 76000**, a T3 od
  77000. Opseg 74000–75999 se ne koristi za test skupove.
- **Kod:** prije gradnje T2 u listu iskorištenih seedova se upisuju 72000–72199, 72990–72992,
  73000–73099 i 74000–74001.
- Ostatak ADR-078 se ne mijenja.

## ADR-079 — TASK-057: preregistracija hibrida A i dotreninga B, test skup T2 (2026-12-12)

**Status:** prihvaćeno kao plan **prije** gradnje T2 i prije ijedne ocjene na T2 (faza 1 iz
ADR-078). Mjeru i primarne budžete je izabrao korisnik 2026-12-12, prije podataka. Zapis:
[`configs/frozen/task-057-hybrid-v1.json`](../../configs/frozen/task-057-hybrid-v1.json); kod:
`src/wildfire_rl/hybrid.py`, `scripts/run_task057_hybrid.py`, testovi `tests/test_hybrid.py`.

**Pitanje.** Na sintetičkoj platformi `dispatch` (postavka S2: buldožeri, standoff 7, trend vatre):
1. **A:** da li hibrid, u kojem prvu jedinicu u 0 h šalje `downwind`, a od 12 h odlučuje postojeći
   v3 osnovni agent, spašava više od samog `downwind`? Bez treninga.
2. **B:** da li to radi isti hibrid kad se v3 modeli dodatno treniraju samo za odluke od 12 h?

**Zašto.** ADR-074: prva odluka (0 h) nema naučivu prednost, a druga (12 h) ima +2–3 pp.
[Analiza gubitaka](../research/TASK_051_LOSS_ANALYSIS.md): agent u 75% slučajeva mijenja prvu
odluku i tu gubi, najviše na požarima gdje `downwind` pogađa tačno.

**Politike:**
- **Hibrid A:** odluka 0 (0 h) je `downwind`; odluke 1–3 (12, 24, 36 h) donosi v3 osnovni model
  istog seeda (`run-3/checkpoints/seed*-base.zip`, 10 seedova, sha256 u configu), deterministički
  i s maskama. Bez treninga.
  - Na **B=1** je hibrid isto što i `downwind` (jedina jedinica ide u 0 h). To je provjera
    ispravnosti, ne test (vidi ispod).
  - Agent u 12 h vidi stanje poslije `downwind` prve jedinice, a ne stanje na koje je treniran;
    zbog toga postoji B.
- **B:** isti hibrid s modelom koji je nastavio trening od v3 osnove istog seeda:
  - samo na TRAIN uzorku (`run-3/sample-train.pkl`, 376 slučajeva, 134 požara, sha256 u configu),
    na B=2, uz slučajni izbor slučaja i varijante po epizodi, kao osnova;
  - wrapper `FirstDecisionByRule`: `reset()` odigra `downwind` u 0 h i vrati opažanje u 12 h, pa
    PPO vidi samo odluke 1–3 (isto opažanje od 82 vrijednosti, iste maske). Nagrada odluke u 0 h
    ne ide PPO-u; uz gamma 1 to je konstanta epizode;
  - **10.000 PPO odluka po seedu** (SB3 dovrši zadnji rollout: 79 × 128 = 10.112), postavke K1e
    sačuvane u modelu, seed učenika s;
  - **checkpoint svakih 2.560 odluka.** Prijedlog iz plana (10.240) je duži od cijelog treninga i
    ne bi dao nijedan checkpoint. Bez prekida su dijelovi isti kao jedan poziv `learn`
    (test); nastavak poslije prekida se bilježi.

**Test skup T2** (gradi se jednom, poslije commita ovog ADR-a):
- prvih **187 prihvaćenih požara** od seeda **76000** naviše, redom, sol `TASK057-test2`, 2
  varijante širenja, mapa 256×256;
- **prihvaćen požar:** generator nađe požar s ≥ 500 no-op ćelija u 32 pokušaja **i** bar jedna od
  2 varijante ima ≥ 500 no-op ćelija. Varijanta ispod praga se izbacuje i bilježi (filter
  TASK-051). Ništa se ne zamjenjuje i ne izbacuje poslije gradnje;
- T2 ne smije preći u T3 (77000+). Kod odbija sve ranije korištene seedove: 72000–72199,
  72990–72992, 73000–73099, 74000–74099 (jedinični testovi), 74100–75999 (slobodno po dopuni
  ADR-078) i starije opsege;
- broj, svi seedovi (prihvaćeni i izbačeni), hash svakog slučaja, hash skupa i sha256 pickle
  fajla idu u `reports/synthetic/task-057-t2-manifest.json`; runner odbija T2 koji se ne slaže.

**Mjera (odluka korisnika, prije podataka).** Primarna mjera je **prosjek** razlike po T2 požaru
(prosjek varijanti, pa 10 seedova). Uvijek se prijavljuju i, jednako vidljivo:
- medijan;
- broj požara gdje je hibrid bolji / lošiji / isti i udio pobjeda;
- egzaktni dvostrani sign test na broju pobjeda;
- prosjek bez najvećeg požara, raspon po seedovima i apsolutni prosjeci svih politika.

Ove mjere su opisne i ne mijenjaju odluku. Ako jedna od njih ide u korist hibrida, to se piše uz
primarni ishod, ali se ne prikazuje kao prolaz testa.

**Primarni testovi (odluka korisnika: B=2 i B=4):**

| Test | Poređenje |
|---|---|
| A_minus_downwind_B2 | hibrid A − `downwind`, B=2 |
| A_minus_downwind_B4 | hibrid A − `downwind`, B=4 |
| B_minus_downwind_B2 | hibrid B − `downwind`, B=2 |
| B_minus_downwind_B4 | hibrid B − `downwind`, B=4 |

**Statistika i pragovi** (kao ADR-072):
- dvostrani upareni sign-flip po požarima (10.000), **Holm preko 4 primarna testa**, dvonivojski
  bootstrap (seed × požar, 10.000), seed 0;
- „pomaže“: Holm p < 0,05 **i** prosjek ≥ 1 pp **i** donja granica 95% intervala > 0;
- hibrid nadmašuje `downwind` na B samo ako pomaže **i** prođe sigurnosni uslov na tom B:
  gornja granica razlike bliskih susreta po epizodi ≤ 0,25 i izgubljenih jedinica po seedu ne više
  od `downwind`;
- **međurezultat u fazi 2a:** Holm traži i B. Zato A u 2a dobija i min(1, 4p), gornju granicu
  konačnog Holm p. A prolazi već u 2a samo ako 4p < 0,05 uz ostala dva uslova; konačna odluka je
  Holm u ADR-080.

**Provjera ispravnosti na B=1** (prije tumačenja): za A i za B, na svakom slučaju gdje `downwind`
šalje jedinicu u 0 h, hibrid mora imati istu prvu akciju i isti spašeni udio, bliske susrete i
izgubljene jedinice kao `downwind`. Slučajevi bez slanja u 0 h se broje. Ako provjera ne prođe,
to je bug: faza staje prije tumačenja.

**Sekundarno (bez Holma, opisno):** A i B − `downwind` na B=1; B − A na B=1, 2 i 4; sve politike
na B=1, 2 i 4 i B4 − B1; udio epizoda u kojima je akcija u 12 h ista kao kod `downwind`; prosječan
broj poslanih jedinica.

**Tok:**
- **2a:** hibrid A i 9 pravila na T2, B=1, 2, 4 → `reports/synthetic/task-057-hybrid-A-v1.json`,
  dopuna ovog ADR-a. B se izvodi u svakom slučaju.
- **2b:** dotrening B (10 seedova), pa B na T2 → `reports/synthetic/task-057-hybrid-B-v1.json`
  (konačni Holm za A i B), ADR-080.
- Ako se B mijenja poslije rezultata A: novi ADR i ocjena na T3 (od 77000, sol `TASK057-test3`).
- **Računanje** (procjena): 2a ~21.300 epizoda, 4–5,5 h; 2b ~8–10 h. Oboje iz korisnikovog
  terminala, najviše 3 radnika, niži prioritet.

**Zatvoreno:** FEDS, VALIDATION, TEST 2024, merge. **Ograde:** sintetički CA i skriptovani
buldožeri, nije dokaz o stvarnom gašenju; A ocjenjuje agenta na stanjima u 12 h na kojima nije
treniran; B nastavlja v3 agente, ne trenira od nule.

### ADR-079 dopuna — T2 izgrađen; faza 1 završena (2026-12-12)

T2 je izgrađen po zamrznutom pravilu, komandom `run_task057_hybrid.py build-t2` iz korisnikovog
terminala (prvi pokušaj u Claude Code-u je ugašen zbog malo RAM-a prije ikakvog zapisa).
[Manifest](../../reports/synthetic/task-057-t2-manifest.json):

| | Vrijednost |
|---|---:|
| prihvaćenih požara | **187** |
| slučajeva (varijanti) | 328 (141 požar s obje varijante, 46 s jednom) |
| korišteni seedovi | 76000–76325 (326 seedova; poslije 76325 ništa) |
| seedovi bez požara ≥ 500 ćelija | 107 |
| požari bez ijedne varijante ≥ 500 ćelija | 32 |
| izbačene varijante ukupno | 110 |
| hash skupa (`set_fingerprint`) | `7ea87756…4081553` |
| sha256 `t2.pkl` | `e96a2e50…f8cc9333` |
| config / kod | `c178fe9e…` / `f9cbb442` |

- Na T2 nije pokrenuta nijedna politika; gradnja pokreće samo generator i no-op prag.
- Procjena za 2a s 328 slučajeva: ~18.700 epizoda, ~3,5–4,7 h na 3 radnika.
- **Uslov prelaska faze 1 je ispunjen:** ADR-079 i config su commitani prije gradnje T2 i prije
  ocjene, testovi prolaze, T2 ima tačno 187 požara, a broj i hashovi su zapisani.

### ADR-079 dopuna — faza 2a: rezultat hibrida A na T2 (2026-12-13)

**Status:** rezultat po zamrznutom planu, bez ikakve promjene. Config `c178fe9e…`, kod `6431a388`;
T2 ima 187 požara i 328 slučajeva. Run je išao iz korisnikovog terminala: 57/57 poslova, 3,6 h.
[Izvještaj](../../reports/synthetic/task-057-hybrid-A-v1.json).

**Provjera ispravnosti B=1: prolazi.** Na svih 328 slučajeva i za svih 10 seedova hibrid daje isto
što i `downwind` (`downwind` je svuda poslao jedinicu u 0 h). A − `downwind` na B=1 je tačno 0.

**Primarni testovi A** (konačni Holm preko 4 dolazi s B u ADR-080; 4p je njegova gornja granica):

| Test | A | `downwind` | Prosjek | 95% CI | p (sirovi) | 4p | Prolazi |
|---|---:|---:|---:|---|---:|---:|:---:|
| A − `downwind`, B=2 | 13,43% | 12,53% | **+0,89 pp** | [−0,09; +1,83] | 0,047 | 0,19 | ne |
| A − `downwind`, B=4 | 14,98% | 14,38% | **+0,60 pp** | [−0,36; +1,49] | 0,18 | 0,73 | ne |

- **A ne prolazi preregistrovani prag ni na B=2 ni na B=4.** Taj ishod ne zavisi od B: prosjek
  je ispod 1 pp, a donja granica intervala je ispod 0. Bootstrap ne zavisi od Holma, pa A ne može
  proći ni u ADR-080.
- **Uvijek prijavljene mjere (opisno, ne odlučuju):**

  | | B=2 | B=4 |
  |---|---:|---:|
  | medijan | +0,40 pp | +0,71 pp |
  | bolji / lošiji / isti požari | 108 / 66 / 13 | 117 / 66 / 4 |
  | udio pobjeda | 58% | 63% |
  | sign test (egzaktni, bez korekcije) | p 0,002 | p 0,0002 |
  | prosjek bez najvećeg požara | +1,17 pp | +0,80 pp |
  | raspon po seedovima | +0,38 do +1,62 pp | +0,07 do +1,25 pp |

  Svih 10 seedova je iznad `downwind` na oba budžeta. Hibrid je bolji na znatno više požara nego
  što je lošiji. Broj pobjeda nije bio primarna mjera, pa se ovo ne prikazuje kao prolaz testa.
- **Sigurnost: neinferiorna.** Bliski susreti su +0,014 (B=2) i +0,048 (B=4) po epizodi; gornje
  granice 0,04 i 0,10 su ispod 0,25. Nijedna jedinica nije izgubljena.
- **Ponašanje:** u 12 h agent u ~24% epizoda bira isti sektor kao `downwind`, a u ostalima drugi.
- **Poređenje s ADR-077 (opisno, drugi test skup):** v3 agent sam je na B=2 bio −1,65 pp ispod
  `downwind`, a hibrid s istim modelima je +0,89 pp. Prepuštanje prve odluke pravilu je uklonilo
  gubitak i dalo mali, dosljedan dobitak, ali ispod praga od 1 pp. To odgovara analizi gubitaka;
  B i dalje ima smisla, jer agent u 12 h vidi stanja na koja nije treniran.
- **Ostala pravila (B=2):** sektori 5,1–8,5%, `downwind` 12,5% (najbolje pravilo). B4 − B1 je
  +5,1 pp za A i +4,5 pp za `downwind`.

**Posljedica po planu:** faza 2b (dotrening B) ide bez ikakve promjene plana, na T2. Konačni Holm
preko 4 testa i odluka za B su u ADR-080.

## ADR-080 — TASK-057 rezultat: ni hibrid A ni dotrening B ne prolaze prag; oba su opisno iznad `downwind` na većini požara (2026-12-13)

**Status:** rezultat, mehanički po planu ADR-079 (config `c178fe9e…`, bez ikakve promjene).
Faza 2b je išla iz korisnikovog terminala: 40/40 poslova, 8,5 h, bez nastavka od checkpointa; kod
`12e1e2cd`. [Izvještaj](../../reports/synthetic/task-057-hybrid-B-v1.json) (sadrži i A);
[izvještaj A](../../reports/synthetic/task-057-hybrid-A-v1.json).

**Provjera B=1: prolazi** za A i za B (identično `downwind` na svih 328 slučajeva, svih 10 seedova).

**Primarni testovi, konačni Holm preko 4:**

| Test | Politika | `downwind` | Prosjek | 95% CI | p | Holm p | Prolazi |
|---|---:|---:|---:|---|---:|---:|:---:|
| A − `downwind`, B=2 | 13,43% | 12,53% | +0,89 pp | [−0,09; +1,83] | 0,047 | 0,19 | ne |
| A − `downwind`, B=4 | 14,98% | 14,38% | +0,60 pp | [−0,36; +1,49] | 0,18 | 0,38 | ne |
| B − `downwind`, B=2 | 13,17% | 12,53% | +0,64 pp | [−0,27; +1,46] | 0,13 | 0,38 | ne |
| B − `downwind`, B=4 | 14,57% | 14,38% | +0,19 pp | [−0,73; +1,03] | 0,65 | 0,65 | ne |

**Uvijek prijavljene mjere (opisno, ne odlučuju):**

| | A, B=2 | A, B=4 | B, B=2 | B, B=4 |
|---|---:|---:|---:|---:|
| medijan | +0,40 pp | +0,71 pp | +0,70 pp | +0,62 pp |
| bolji / lošiji / isti požari | 108 / 66 / 13 | 117 / 66 / 4 | 116 / 63 / 8 | 106 / 78 / 3 |
| udio pobjeda | 58% | 63% | 62% | 57% |
| sign test (bez korekcije) | 0,002 | 0,0002 | 0,0001 | 0,046 |
| prosjek bez najvećeg požara | +1,17 pp | +0,80 pp | +0,89 pp | +0,37 pp |
| raspon po seedovima | +0,38 do +1,62 | +0,07 do +1,25 | +0,14 do +1,19 | −0,52 do +1,23 pp |

**Sigurnost:** neinferiorna za A i B na B=2 i B=4. Bliski susreti su +0,014 do +0,048 po
epizodi (gornje granice ≤ 0,10 < 0,25); nijedna jedinica nije izgubljena.

**Sekundarno (bez Holma):**
- **B − A:** −0,25 pp na B=2 (p 0,09; 89 / 88 požara) i −0,41 pp na B=4 (p 0,008; 94 / 90). Dotrening
  nije pomogao hibridu; u prosjeku je malo lošiji, a po broju požara izjednačen.
- **Trening B (TRAIN požari):** optimizer se pomjerao (KL ~0,012, clip ~0,08), a povrat od 12 h
  je porastao kod 8 od 10 seedova (~13,1% → ~14,4%). Kao u ADR-077, dobitak na trening požarima
  se ne prenosi na nove.
- **Ponašanje:** A i B u 12 h biraju isti sektor kao `downwind` u ~23% epizoda.
- **B4 − B1:** A +5,1 pp, B +4,7 pp, `downwind` +4,5 pp.

**Zaključak TASK-057 (simulator, buldožeri, S2):**
1. Nijedna od 4 preregistrovane tvrdnje ne prolazi prag (prosjek ≥ 1 pp, Holm p < 0,05, donja
   granica > 0). Hibrid **nije pokazan** kao bolji od `downwind` u smislu plana.
2. Opisno su sve četiri varijante iznad `downwind`: bolje na 57–63% požara, s pozitivnim medijanom.
   A je iznad `downwind` na svih 10 seedova. Efekat je mali (~0,2–0,9 pp) i ispod praga.
3. Prepuštanje prve odluke pravilu je glavni pomak: isti v3 modeli su sami bili −1,65 pp
   (ADR-077, drugi test skup), a kao hibrid su +0,89 pp.
4. Dodatni trening samo za odluke od 12 h (B) ne dodaje ništa preko A.

**Uslov prelaska na fazu 3 je ispunjen** (A i B su zapisani). Za fazu 4 (stvarni TRAIN) uslov iz
ADR-078 traži prednost koja prolazi prag ADR-079. To **nije ispunjeno**, pa faza 4 traži izričitu
odluku tima s razlogom. T2 je iskorišten; T3 (77000+) ostaje netaknut. VALIDATION i TEST 2024 ostaju
zatvoreni.

## ADR-081 — TASK-007: prioritetna područja (RQ-002 / H2) na sintetičkoj platformi (2026-12-14)

**Status:** prihvaćeno kao plan 2026-12-14, **prije** koda, prije gradnje T3 i prije ijednog
mjerenja. Korisnik je izabrao parametre iz tačke 12 (težina 10, prag 3 pp, zona poluprečnika 8 s
≥ 20 ćelija, primarni budžeti B=2 i B=4). Plan se zamrzava u
`configs/frozen/task-007-priority-v1.json` i više se ne mijenja. Grana `f/task-007-priority`,
poseban PR iz `main`.

**Pitanje (RQ-002 / H2 iz [protokola](../research/PROTOCOL.md)):** smanjuje li agent prilagođen
prioritetu (dotreniran s većom težinom za prioritetnu zonu) gubitke u zoni u odnosu na isti agent
dotreniran bez težine, i koliko ga to košta u ukupnoj šteti? H2: prioritetni gubici padaju, ukupna
šteta može porasti. H2 može biti odbačena.

**Zašto sada i zašto ovako** ([preostali posao](../research/PROJECT_REMAINING_WORK.md)): TASK-007
je bio P1 poslije glavnog pitanja, pa blokiran P-11 (ADR-063/065), pa odgođen iza TASK-050/051, i
nije ušao u faze ADR-078. Sintetički požari imaju oko 0,1% urbanih ćelija, a nagrada nema težina,
pa postojeća platforma nema prioritetnog signala. Zato se zona pravi namjerno.

**Šta se ne mijenja:** fizika širenja, gorivo, akcije, odluke (0/12/24/36 h), postavka S2
(buldožeri, standoff 7, trend obilježja), stara mjera spašenog udjela, T2 i svi raniji rezultati.
Sve novo je opcija isključena po defaultu; test mora pokazati da je bez nje okruženje bit po bit
isto kao `dispatch-line-v3`. Stvarni FEDS podaci (TRAIN, VALIDATION, TEST 2024) se ne koriste.

### 1. Prioritetna zona (samo vrijednost, ne gorivo)

- Zona je **maska vrijednosti** na postojećem gorivu. Gorivo i širenje ostaju isti, pa je požar
  bez intervencije identičan požaru bez zone.
- Gradi se deterministički iz slučaja i soli (`TASK007-zone`), iz no-op izgorjele površine (ista
  privilegovana informacija koju filter ≥ 500 ćelija već koristi):
  1. kandidati su nove no-op izgorjele ćelije na udaljenosti 30–70% najveće udaljenosti no-op
     rasta od početne vatre;
  2. sektor (od 8, gledano iz težišta početne vatre) bira se **ravnomjerno** među sektorima koji
     imaju kandidate, pa ćelija ravnomjerno unutar sektora. Time zona nije uvijek niz vjetar, pa
     zaštita zone nije isto što i `downwind`;
  3. zona = gorive ćelije u krugu poluprečnika **8 ćelija** oko izabrane ćelije, bez početne vatre;
  4. slučaj se prihvata ako u no-op izgori **≥ 20 ćelija zone**; inače se deterministički probaju
     sljedeći kandidati (najviše 16), pa se slučaj izbacuje i zapisuje.
- Zona se pravi posebno za svaku varijantu širenja (svaka varijanta ima svoj no-op).

### 2. Šta agent vidi (proširenje opažanja) i start iz v3

- Novi ugovor `dispatch-line-v3p`: 82 postojeće vrijednosti, pa 10 novih:
  - po sektoru (8): kosinus ugla između smjera sektora i smjera od težišta trenutne vatre prema
    težištu neizgorjelog dijela zone (0 kad je zona sva izgorjela);
  - globalno (2): udaljenost do zone (log skala, ograničeno) i udio zone koji je već izgorio.
- **Prenos težina:** novi model ima isti oblik kao v3, osim ulaznog sloja s 92 ulaza. Težine za
  82 stara ulaza se kopiraju iz v3 modela seeda, a za 10 novih ulaza su **nula**. Na startu je
  politika zato tačno v3 (test: iste akcije i iste vrijednosti na istim opažanjima).

### 3. Nagrada

- Težina ćelije: 1 izvan zone, `w` u zoni. Nagrada odluke k = (ponderisani no-op prirast u
  prozoru k − ponderisana naplaćena šteta agenta u prozoru k) / ponderisani no-op ukupno. Naplata
  je ista kao do sada (`score_line_damage`: izgorjelo ili linija u no-op otisku).
- S `w = 1` nagrada je bit po bit stara nagrada (test).

### 4. Uslovi treninga (dotrening iz v3, 10 seedova 0–9)

| Uslov | Opažanje | Nagrada | Uloga |
| --- | --- | --- | --- |
| **P (prioritet)** | v3p | `w = 10` | prioritetna adaptacija iz H2 |
| **K (kontrola)** | v3p | `w = 1` | isto opažanje i isti trening, bez težine |

- Isti start (v3 seeda s nultim novim ulazima), ista podešavanja K1e (lr 3e-4, n_steps 128, batch 32,
  10 epoha, clip 0,2, ent 0,03, gamma 1), isti broj odluka kao B u ADR-079: **10.000 traženih
  (10.112 uzetih)**, sve četiri odluke (bez hibrida, jer zona može tražiti drugačiju prvu odluku).
- Trening požari: zamrznuti TRAIN uzorak TASK-051 (`sample-train.pkl`, 72000–72199), sa zonama
  iz iste konstrukcije (sol `TASK007-zone-train`). Budžet u treningu B=2, kao v3 osnova i
  dotrening B (ADR-079); 10.112 odluka je oko 2.500 epizoda.
- `w = 10` je izabran tako da zona (~100–200 ćelija) nosi otprilike pola ponderisane no-op štete
  tipičnog požara; jedna težina drži računanje u jednoj noći.

### 5. Test skup T3

- Po ADR-078: prvih **187** prihvaćenih požara od seeda **77000**, sol `TASK057-test3`, 2 varijante,
  isti filter (no-op rast ≥ 500 ćelija), plus pravilo zone iz tačke 1. T3 je bio rezerva za
  promjenu plana B; B se nije mijenjao, pa je T3 netaknut. Seedovi 78000+ ostaju rezerva (T4).
- T3 se gradi tek poslije zamrzavanja ovog plana i gleda se jednom.

### 6. Mjere

- **Prioritetni gubitak** (primarno): naplaćene ćelije zone / ćelije zone izgorjele u no-op, po
  slučaju; manje je bolje. Prosjek po požaru preko varijanti, pa preko seedova.
- **Ukupni spašeni udio** (stara mjera, bez težina): cijena prioriteta.
- **Ponderisani spašeni udio** (nagrada treninga): opisno.
- **Sigurnost:** bliski susreti i izgubljene jedinice, kao ADR-079.

### 7. Primarni testovi, statistika i prag

- **2 primarna testa:** P − K u prioritetnom gubitku na **B=2** i **B=4**.
- Statistika kao ADR-079: upareni sign-flip test po požaru, Holm preko 2, dvonivojski bootstrap
  (seed × požar) za 95% interval.
- **H2 je podržana na budžetu** ako: Holm p < 0,05 **i** prosječno smanjenje prioritetnog gubitka
  ≥ **3 pp** **i** gornja granica intervala < 0.
- **Cijena (uvijek prijavljena, ne odlučuje):** P − K u ukupnom spašenom udjelu s intervalom. H2
  dozvoljava pad; ako je pad veći od 2 pp, to se ističe u zaključku.
- **Uvijek prijavljeno, ne odlučuje:** medijan, broj požara gdje je P bolji / lošiji / isti, sign
  test, raspon po seedovima, prosjek bez najvećeg požara.

### 8. Sekundarno (bez Holma, opisno)

- P i K naspram pravila `toward_zone` (legalni sektor najbliži smjeru zone; ako nijedan, `downwind`)
  i naspram `downwind`, u obje mjere.
- Zamrznuti v3 (nule na novim ulazima = v3) kao referenca.
- Ponašanje: koliko često P bira sektor prema zoni, po odluci.

### 9. Provjere prije i tokom runa

- Test identiteta: bez zone okruženje je bit po bit `dispatch-line-v3`; `w = 1` daje staru nagradu;
  prošireni model na startu daje iste akcije i vrijednosti kao v3.
- Hashovi: v3 modeli i TRAIN uzorak kao u ADR-079; T3 manifest s otiskom skupa.
- Novi testovi s torch-om idu u `tests/ci_expected_skips.txt`.

### 10. Računanje (procjena, iz korisnikovog terminala, najviše 3 radnika)

| Dio | Procjena |
| --- | --- |
| Gradnja T3 sa zonama | ~45 min |
| Dotrening: 20 modela (P i K × 10 seedova) × ~2 h | ~13–14 h na 3 radnika |
| Ocjena: 20 modela + 10 zamrznutih v3 × B=2, 4, plus pravila | ~3–4 h |
| **Ukupno** | **~17–19 h**, u dva pokretanja (trening preko noći, pa ocjena) |

### 11. Ishodi i šta znače

- **H2 podržana:** težina u nagradi pomjera kompromis; prijavljuje se i cijena u ukupnoj šteti.
- **H2 nije podržana:** agent s istom informacijom ne nauči čuvati zonu bolje od kontrole.
- **`toward_zone` jednako dobar ili bolji od P** (opisno): kao kod H1, jednostavno pravilo rješava
  problem.
- U svakom ishodu RQ-002 dobija preregistrovan odgovor u simulatoru, uz ogradu da je zona
  sintetička. Zaključak o H1 (ADR-077–080) se ne mijenja. Faza 4 (stvarni TRAIN) ostaje poslije
  TASK-007; prioritetni gubitak na stvarnom gorivu 91 može ući u njenu preregistraciju samo kao
  sekundarna mjera.

### 12. Odluke korisnika (2026-12-14, prije podataka)

1. Jedna težina, `w = 10` (ne 10 i 50).
2. Prag za prioritetni gubitak **3 pp** (korisnik je dao 3 ili 4; uzeto je 3 prije ikakvih podataka).
   Granica cijene od 2 pp ostaje samo za isticanje u zaključku.
3. Zona poluprečnika 8 ćelija, prihvaćena ako u no-op izgori ≥ 20 njenih ćelija.
4. Primarni budžeti B=2 i B=4.

### Dopuna 2026-12-14 — kod i zamrznuti config (prije T3)

- **Config:** [`configs/frozen/task-007-priority-v1.json`](../../configs/frozen/task-007-priority-v1.json),
  sha256 `7cfb855a76b17d97ea900a00e2a97530bdeb1a33a476ca7ae821329a3907a54b`. Isti v3 modeli i TRAIN
  uzorak (sa sha256) kao ADR-079.
- **Kod:** `src/wildfire_rl/priority.py` (zona, `PriorityLineEnv`, `toward_zone`, `widen_model`) i
  `scripts/run_task007_priority.py` (`build`, `run --phase train`, `run --phase eval`). Postojeći
  moduli se ne mijenjaju; `PriorityLineEnv` nasljeđuje `DispatchLineEnv`.
- **Testovi (napisani prije koda, 21):** zona je deterministička i ispravna; s `w = 1` i bez
  obilježja okruženje je bit po bit `dispatch-line-v3`; s obilježjima je prvih 82 vrijednosti i
  nagrada ista; povrat = ponderisani spašeni udio; no-op gubi cijelu zonu; prošireni model na
  startu daje iste vjerovatnoće i vrijednosti kao v3; T3 graditelj uzima prve prihvaćene požare
  redom i ne zavisi od broja radnika; analiza nalazi poznati efekat i odbija efekat ispod 3 pp.
  Dva testa s torch-om su u `tests/ci_expected_skips.txt`.
- **Napomena o uzorku za trening:** slučajevi TRAIN uzorka bez zone se izbacuju i zapisuju pri
  gradnji (isti skup za P i K).
- **Nije pokrenuto:** T3 nije izgrađen i nijedna politika nije ocijenjena.

### Dopuna 2026-12-14 — T3 i zone za trening izgrađeni (bez ijedne politike)

- **T3:** 187 požara, 321 slučaj, seedovi 77000–77340 (114 seedova bez požara, 40 požara bez
  varijante, 133 izbačene varijante, **nijedna zbog zone**), ~30 min na 3 radnika, commit `8eec6a7`.
  Manifest: [`reports/synthetic/task-007-t3-manifest.json`](../../reports/synthetic/task-007-t3-manifest.json)
  (otisak skupa, otisak zona, sha256 pickla).
- **Zone:** sve prihvaćene iz prvog pokušaja; 116–197 ćelija (medijan 197), u no-op izgori 20–197
  (medijan 122). Sektori zone su ravnomjerni (37–47 po sektoru), pa zona nije uvijek niz vjetar.
- **TRAIN uzorak:** zona za svih 376 slučajeva (0 izbačenih), isti skup za P i K.
- Nijedna politika nije pokrenuta na T3. Sljedeće: `run --phase train`.

### Dopuna 2026-12-14/15 — dotrening P i K završen (TRAIN požari, opisno)

- 20 modela (P i K × 10 seedova), po 10.112 odluka na 376 TRAIN slučajeva, ~1,3–1,5 h po modelu na
  3 radnika, bez prekida; svih 20 hashova se slaže s fajlovima.
- Optimizer se pomjerao: prosječni KL 0,014–0,018, clip 0,08–0,11 po modelu (slično dotreningu B).
- Prosječni povrat zadnjih 100 epizoda (prvih 5 naspram zadnjih 5 iteracija): P 0,144 → 0,160 (raste
  kod 7/10 seedova), K 0,142 → 0,140 (5/10). Povrat P je ponderisan, a K nije, pa ih ovaj broj ne
  poredi; to je samo provjera da je trening tekao. Ništa se ne zaključuje prije ocjene na T3.

## ADR-082 — TASK-007 rezultat: prioritetna adaptacija smanjuje gubitak zone za ~4 pp bez mjerljive cijene; pravilo `toward_zone` čuva zonu još više (2026-12-15)

**Status:** rezultat po planu ADR-081, bez izmjena poslije podataka. Izvještaj:
[`reports/synthetic/task-007-priority-v1.json`](../../reports/synthetic/task-007-priority-v1.json)
(config `7cfb855a…`, kod `74d960b`, T3: 187 požara / 321 slučaj). Ocjena je trajala 5,5 h na 3
radnika (46 CPU-sati s treningom). Samo sintetički požari; FEDS, VALIDATION i TEST 2024 nisu korišteni.

**Primarno (Holm preko 2; gubitak zone = naplaćene ćelije zone / ćelije zone izgorjele u no-op):**

| Test | K | P | K − P | 95% CI | p | Holm p | H2 |
|---|---:|---:|---:|---|---:|---:|---|
| B=2 | 86,9% | 82,9% | **+4,04 pp** | [+2,38; +5,89] | 0,0001 | 0,0002 | **podržana** |
| B=4 | 86,0% | 82,0% | **+4,00 pp** | [+2,43; +5,73] | 0,0001 | 0,0002 | **podržana** |

Sva tri uslova su ispunjena na oba budžeta: Holm p < 0,05, prosjek ≥ 3 pp, donja granica > 0.

**Uvijek prijavljeno (opisno):**

| | B=2 | B=4 |
|---|---:|---:|
| medijan K − P | +0,69 pp | +1,21 pp |
| požari: P bolji / lošiji / isto | 113 / 49 / 25 | 124 / 41 / 22 |
| udio pobjeda | 60% | 66% |
| sign test | < 0,001 | < 0,001 |
| prosjek bez najvećeg požara | +3,80 pp | +3,75 pp |
| raspon po seedovima | +0,68 do +6,38 pp | +1,29 do +6,12 pp |

Efekat je pozitivan kod svih 10 seedova, ali je raspoređen neravnomjerno: medijan je oko 1 pp, a
prosjek od 4 pp nosi dio požara gdje P sačuva velik dio zone.

**Cijena u ukupnoj šteti (P − K, spašeni udio bez težina):** −0,12 pp [−1,26; +1,03] na B=2 i
−0,18 pp [−1,25; +0,90] na B=4; po broju požara izjednačeno (93/93 i 90/96). Pad nije veći od 2 pp,
pa nije istaknut. **Mjerljive cijene nema.** H2 je dozvoljavala rast ukupne štete; on nije opažen.

**Sigurnost:** bliski susreti P − K −0,005 i −0,001 po epizodi (intervali unutar ±0,033); nijedna
izgubljena jedinica (P, K i V).

**Sekundarno (bez Holma):**

| B=2 (B=4 slično) | gubitak zone | spašeno ukupno | ponderisano spašeno (w = 10) |
|---|---:|---:|---:|
| `toward_zone` (pravilo) | **70,5%** | 9,0% | **17,3%** |
| P (prioritet) | 82,9% | 10,7% | 13,4% |
| K (kontrola) | 86,9% | 10,8% | 11,8% |
| V (v3, bez dodatnog treninga) | 88,9% | 10,4% | 10,8% |
| `downwind` | 89,4% | 10,3% | 10,9% |

- **Pravilo `toward_zone` čuva zonu mnogo više od P:** gubitak zone je za 12,4 pp manji (B=2;
  12,6 pp na B=4), a ukupno spasi 1,7–1,9 pp manje (interval uključuje nulu). Na ponderisanoj mjeri,
  za koju je P treniran, pravilo je bolje (17,3% naspram 13,4%).
- **P naspram `downwind`:** gubitak zone 6,6–6,7 pp manji; ukupno +0,4–0,5 pp (nije značajno).
- **K − V:** i sam dotrening s obilježjima zone, bez težine, smanjuje gubitak zone za ~2 pp; težina
  dodaje još ~4 pp (P naspram V ukupno ~6 pp).
- **Ponašanje (prva odluka):** smjer `toward_zone` bira P u 30%, K u 23% i v3 u 19–20% slučajeva.

**Zaključak TASK-007 (RQ-002 / H2; simulator, buldožeri, S2, sintetička zona):**
1. **H2 je podržana po planu na oba budžeta:** agent dotreniran s težinom zone gubi ~4 pp manje
   zone od istog agenta bez težine, bez mjerljivog rasta ukupne štete.
2. **Jednostavno pravilo `toward_zone` čuva zonu još znatno više** (~12 pp manje gubitka od P), uz
   mali, neznačajan pad ukupne spašene površine. Kao kod H1, RL uči u dobrom smjeru, ali ne
   dostiže jednostavno pravilo na cilju za koji je treniran.
3. Efekat je stvaran (svih 10 seedova, 60–66% požara), ali skroman (medijan ~1 pp).
4. Ograde: zona je sintetička (maska vrijednosti, ne naselje), jedna težina (10), jedan učenik
   (MaskablePPO, 10.112 odluka dotreninga). Zaključak o H1 (ADR-077–080) se ne mijenja. T3 je
   iskorišten; seedovi 78000+ ostaju slobodni. Sljedeće po dogovoru: faza 4 (stvarni TRAIN).

## ADR-083 — Faza 4: hibrid A na stvarnim FEDS TRAIN požarima (TASK-052) (2026-12-15)

**Status:** prihvaćeno kao plan 2026-12-15, **prije** ijedne politike na stvarnom požaru. Korisnik je
prihvatio odluke D1–D7 (2026-12-15). Plan je zamrznut u `configs/frozen/task-052-real-train-v1.json`
(sha256 `527968abf8e4d242b48588d49fed96dcaee246d8b630bb8ef6162b2e1928cc89`) i više se ne mijenja; svaka izmjena ide u dopunu ovog ADR-a prije rezultata.
Program cijele završne faze: [FINAL_PHASE_PLAN](../research/FINAL_PHASE_PLAN.md). Grana
`f/task-052-real-fires`, PR #36.

**Razlog za fazu 4 (D1, ADR-078 traži zapis jer prag ADR-079 nije prođen):** uslov 2 timske definicije
„gotovo" (2026-12-06) traži provjeru na stvarnim TRAIN početcima, a protokol predviđa stvarne podatke.
Faza 4 se opravdava tim uslovom, ne pragom ADR-079.

**Pitanje:** radi li politika naučena na sintetičkim požarima tehnički ispravno na stvarnim
početcima (FEDS obod i front, LANDFIRE gorivo i teren, gridMET vrijeme), i kako se hibrid A odnosi
prema `downwind` na 98 stvarnih TRAIN požara? Širenje vatre je i dalje naš CA simulator.

**Provjera izvodljivosti (2026-12-15, samo učitavanje, bez simulacije):** rasteri su 256×256 (180 m)
za svih 98 požara. Novi kod (`real_cases.load_real_line_cases`, cijeli raster, vjetar 0,10) učitava
98/98 požara: mapa 256×256, 60 h vremena, nijedna ćelija početne vatre izvan mape (medijan 116 ćelija
do ruba, 1 požar bliže od 20). Kod 35 požara dio fronta leži na negorivoj ćeliji (CA je ne pali);
to se bilježi po požaru u manifestu. Urbano gorivo 91 je u isječku 128×128 bilo kod 60/98 požara; na
cijelom rasteru se broji pri pripremi.

**Plan (D2–D7, zamrznut):**
1. **Podaci:** samo 98 TRAIN požara iz `data/manifests/feds-episode-cohort-v1.json` (sha256 u configu),
   gridMET `feds-episode-weather-train-v1.json` (sha256 u configu), rasteri i maske provjereni
   checksumom (`feds_simfire_setup`). VALIDATION i TEST se ne otvaraju; kod odbija sve osim TRAIN.
2. **Mapa (D7):** cijeli raster 256×256 (ista veličina kao trening v3), bez isječka 128×128.
3. **Vjetar (D3):** midflame = 0,10 × gridMET vjetar na 10 m (kao trening i ADR-031).
4. **Varijante (D5):** 2 CA sjemena po požaru (`spread_variant`, sol `TASK052-train`).
5. **Filter (D4):** varijanta se ocjenjuje ako no-op vatra za 60 h izgori ≥ 500 novih ćelija; požar
   ako bar jedna varijanta prođe. Požari ispod praga se navode s rastom; ništa se ne izbacuje poslije
   rezultata. Ako prođe manje od 20 požara, `run` odbija pokretanje, a sljedeći korak se odlučuje u
   dopuni ovog ADR-a prije ikakvog poređenja.
6. **Okruženje:** `DispatchLineEnv` S2 (buldožeri, standoff 7, trend obilježja, 82 vrijednosti),
   odluke u 0/12/24/36 h. **Bez treninga na stvarnim požarima.**
7. **Politike (D2):** primarno hibrid A (10 v3 modela iz ADR-079, isti sha256) i `downwind` na B=1, 2, 4;
   opisno v3 sam i 8 sektorskih pravila na B=2; na urbanom podskupu (gorivo 91 izvan početne vatre,
   ≥ 20 ćelija zone izgori u no-op) P iz ADR-082 (10 modela, sha256 u configu), `toward_zone` i
   `downwind` u `PriorityLineEnv` s težinom 10, na B=2, samo opisno.
8. **Mjera:** spašeni udio (`saved_fraction`) s no-op referencom istog sjemena; jedinica je požar
   (prosjek varijanti, pa 10 sjemena).
9. **Kapija za VALIDATION (D6):** prolazi samo ako vrijedi sve troje:
   - *tehnički:* svih 98 TRAIN požara učitano, B=1 identitet hibrida A i `downwind` prolazi, A nema
     nedozvoljenih akcija (opservacije su konačne; okruženje to provjerava);
   - *učinak:* prosjek po požarima (A − `downwind`) na B=2 ≥ 0;
   - *sigurnost:* na B=2 gornja 95% granica razlike bliskih susreta ≤ 0,25 i izgubljene jedinice po
     sjemenu ne više od `downwind` (pravilo ADR-079).
   Prolaz otvara pisanje plana za VALIDATION (ADR-084); ne pokreće VALIDATION.
10. **Statistika:** TRAIN je razvojni skup, pa je sve opisno: prosjek, medijan, 95% interval
    (bootstrap sjeme × požar), sign-flip p, bolji/gori/isti požari, min i max po sjemenu; bez Holma.
11. **Računanje:** `prepare` u `.venv` (rasterio, pyproj; učitavanje i no-op vatre, ~10–20 min), `run` u
    `rl-venv` (~11–12 hiljada epizoda, ~2–4 h na 3 radnika), iz korisnikovog terminala; posao koji je
    završen se ne ponavlja (nastavak istom komandom).
12. **Ograničenja:** stvarni početni uslovi, gorivo, teren i vrijeme, ali širenje je CA sa zamrznutom
    kalibracijom ADR-031; nije dokaz o stvarnom gašenju. TRAIN požari su ranije korišteni (ADR-031/032),
    pa su razvojni skup. v3 agenti nisu vidjeli stvarne mješavine goriva, urbano gorivo ni stvarne oblike
    početne vatre.

**Kod i testovi (2026-12-15, prije pokretanja):** `src/wildfire_rl/real_cases.py` (`line_case`,
`load_real_line_cases`, `urban_zone`, `build_real_set`), `synthetic_real_cases.build_real_episode`
dobija opcije `crop_size` i `wind_adjustment` (stari podrazumijevani 128 i 0,3 ostaju), skripta
`scripts/run_task052_real_train.py` (`prepare`, `run`, `check_config`, `job_plan`, `analyse`).
26 testova u `tests/test_real_cases.py` napisano je prije koda (konstante, mapa i vjetar, odbijanje
TEST-a, varijante i filter, urbana zona, kapija D6 na redovima s poznatim efektom, config, cijeli
runner); testovi s torchom i lokalnim podacima su u `tests/ci_expected_skips.txt`.

**Dopuna — priprema (2026-12-15, korisnikov terminal, `prepare` u `.venv`, 77 s; nijedna politika nije
pokrenuta):** 98/98 TRAIN požara učitano i provjereno. Filter ≥ 500 no-op ćelija prolazi **46 požara**
(81 varijanta: 35 požara s obje, 11 s jednom); 52 požara su ispod praga (18 ispod 100 ćelija, 34 između
100 i 499) i navedeni su u manifestu s rastom. 46 ≥ 20, pa se ocjena pokreće po planu, bez izmjene.
Rast no-op vatre (sve varijante): medijan 378 ćelija, 25–75 % 103–900, najviše 7.190; 1 varijanta
dodiruje rub mape. Urbano gorivo 91 postoji kod 87 požara, ali u no-op vatri gori kod 14; urbani
podskup (≥ 20 izgorjelih ćelija zone) ima **3 požara / 6 varijanti** (Camp, Woolsey, Viewpoint), pa
je P na urbanoj zoni samo ilustracija. Manifest `reports/synthetic/task-052-real-train-manifest.json`
(sha256 `869fdefc…`, kod `d3e66f5`, config `527968ab…`); `real-train.pkl` 579 MB. Procjena ocjene:
~4.200 epizoda, ~1 h na 3 radnika.

**Dopuna — rezultat (2026-12-16, korisnikov terminal, `run` u `rl-venv`, 3 radnika, 52 min, 63 posla;
izvještaj `reports/synthetic/task-052-real-train-v1.json`, sha256 `6040b319…`). Kapija D6 PROLAZI:**
- *Tehnički:* 98/98 požara učitano; B=1 identitet hibrida A i `downwind` tačan na svih 81 varijanti
  (0 razlika); 0 nedozvoljenih akcija; 0 izgubljenih jedinica.
- *Učinak:* A − `downwind` na B=2 = **+0,07 pp** (95% [−0,48; +0,71], sign-flip p 0,83; bolji na 16,
  gori na 10, isti na 20 od 46 požara; po sjemenu −0,42 do +0,57 pp). Prag D6 (≥ 0) je ispunjen; razlika
  nije statistički različita od nule. B=4: +0,13 pp [−0,49; +0,87], bolji na 23, gori na 10.
- *Sigurnost:* razlika bliskih susreta na B=2 0,00 [−0,03; +0,03] ≤ 0,25; izgubljenih jedinica 0 i 0.
- *Opisno (B=2):* spašeni udio je mali za sve politike: `downwind` 1,99 %, A 2,05 %, v3 sam 2,03 %,
  najbolje sektorsko pravilo `sector0` 2,48 %, ostala 0,77–1,72 %. Kod oko polovine epizoda linija ne
  spasi ništa (medijan 0; `downwind` B=2: 52 % epizoda s nulom, 12 % iznad 5 %, najviše 36,8 %). A drugu
  jedinicu šalje kao `downwind` u 21 % slučajeva. v3 − `downwind` +0,05 pp [−0,77; +0,90].
- *Urbani podskup (3 požara, 6 varijanti, ilustracija):* gubitak zone P 98,3 %, `downwind` 99,8 %,
  `toward_zone` 100 %; na tim velikim požarima linije gotovo ne mijenjaju urbanu štetu.
- *Tumačenje:* politika naučena na sintetičkim požarima radi tehnički ispravno na stvarnim početnim
  uslovima i nije lošija od pravila, uz istu sigurnost. Na stvarnim TRAIN požarima u našem CA (vjetar
  0,10) linije buldožera spase malo, pa su razlike između politika male. Ovo je razvojni rezultat
  (TRAIN), ne potvrda. Prolaz kapije otvara pisanje plana za VALIDATION (ADR-084); VALIDATION se ne
  pokreće bez tog plana i odluke korisnika.

## ADR-084 — Faza 5: VALIDATION 2023, jednom (TASK-052) (2026-12-17)

**Status:** prihvaćeno kao plan 2026-12-17, **prije** preuzimanja ijednog VALIDATION ulaza i prije
ijedne politike na VALIDATION požaru. Korisnik je izabrao pitanje („jednak ili malo bolji, uz opravdane
razloge"), granicu 2 pp i pravilo za mali uzorak (test od 5 požara). Plan je zamrznut u
`configs/frozen/task-052-real-validation-v1.json` (sha256 `9698725d756ba70796e1134703e118028e367845e0944747a1ac5bf5f6b36435`). VALIDATION se ocjenjuje **jednom**;
poslije rezultata se ništa ne mijenja.

**Razlog:** kapija D6 faze 4 je prošla (ADR-083, dopune); protokol (ADR-078) ocjenjuje VALIDATION
jednom sa zaključanom politikom.

**Plan:**
1. **Sve kao faza 4** (ADR-083): isti v3 i P modeli (sha256), isti hibrid A, `downwind`, 8 pravila, v3
   sam, urbani podskup; cijeli raster 256×256, vjetar 0,10, 2 varijante, filter ≥ 500 ćelija, S2
   okruženje, iste mjere, statistika i pravilo sigurnosti. Bez treninga. Nova sol `TASK052-validation`.
2. **Podaci:** 20 VALIDATION požara iz istog manifesta (sha256 `013be9a1…`). LANDFIRE gorivo i teren
   preuzimaju se ponovo i porede s commitanim izvještajem ranije gradnje
   (`configs/frozen/feds-validation-input-reference-v1.json`, sha256 u configu); poklapanja se bilježe.
   Na TRAIN-u su se gorivo i teren poklopili 98/98; hash npz maske se ne ponavlja između gradnji (0/98),
   pa se maske bilježe brojem ćelija. Vrijeme: novi gridMET fajl iz arhiva 2023
   (`--split validation`); njegov sha256 ide u manifest i u dopunu ovog ADR-a prije ocjene.
3. **Glavno pitanje (neinferiornost):** donja granica 95% intervala (bootstrap sjeme × požar) prosjeka
   po požarima (A − `downwind`) spašenog udjela na B=2 je **iznad −2 pp**, tehničke provjere prolaze
   (svih 20 požara učitano, B=1 identitet, 0 nedozvoljenih akcija) i sigurnost nije lošija (pravilo
   ADR-079). Tada je presuda **„nije lošiji"** (jednak u granici od 2 pp).
4. **Drugo pitanje, samo ako je prvo prošlo (fiksni redoslijed, bez dodatne korekcije):** **„bolji"**
   ako je sign-flip p < 0,05, prosjek ≥ 0 i donja granica intervala > 0. „Malo bolji" se tvrdi samo
   tada; inače se poboljšanje prijavljuje samo opisno.
5. **Mali uzorak:** ako filter prođe manje od 5 požara, testa nema; rezultat je samo opisan (presuda
   „descriptive_only"). Filter se ne mijenja.
6. **Presude:** `better`, `not_worse`, `not_shown` (donja granica ≤ −2 pp), `failed_check` (tehnička
   provjera ili sigurnost pala), `descriptive_only`. Svaka se prijavljuje s istom težinom.
7. **Uvijek prijavljeno:** prosjek, medijan, interval, p, bolji/gori/isti požari, min i max po sjemenu,
   B=1 i B=4, v3 i pravila na B=2, urbani podskup, požari ispod praga s rastom.
8. **Ograničenja:** širenje je CA sa zamrznutom kalibracijom ADR-031, ne stvarno gašenje; 20 VALIDATION
   požara je jednom ocijenjeno u SimFire studiji (ADR-031, drugi simulator i pitanje, nikad ove
   politike); malo požara → široki intervali; „nije lošiji u granici 2 pp" je slabija tvrdnja od
   „jednak".

**Kod i testovi (2026-12-17, prije preuzimanja):** `real_cases` dozvoljava TRAIN i VALIDATION (TEST se
odbija); runner čita split iz configa (`paths_for`, `compare_receipts`, presuda `_decision`); 13 novih
testova napisano je prije koda (konstante, sol, presude na redovima s poznatim efektom, mali uzorak,
config, referenca ulaza, poređenje hasheva). Svih 39 testova u `tests/test_real_cases.py` prolazi.

**Koraci (korisnikov terminal):** preuzimanje ulaza (`data-venv`: FEDS 2023 slojevi, LANDFIRE za 20
požara, gridMET 2023, uzorkovanje vremena), zatim `prepare` (`.venv`) → dopuna ovog ADR-a (sha256
vremena, poklapanje ulaza, broj požara) → `run` (`rl-venv`, jednom) → dopuna s presudom.

**Dopuna — ulazi (2026-12-17, prije `prepare` i prije ijedne politike):** FEDS 2023 slojevi su
preuzeti i MD5 se slaže (obod `ad32170e…`, front `f3be707e…`). Ponovno preuzimanje LANDFIRE goriva za
20 požara iz 2023. nije uspjelo: servis `Landfire_LF2022` je ukinut (HTTP 404 za svih 20; u katalogu
LANDFIRE-a folder LF2022 više ne postoji). LF2023 se ne koristi, jer vjerovatno već sadrži posljedice
samih požara iz 2023 (curenje informacije). Umjesto toga korišteni su originalni VALIDATION folderi
ranije gradnje (Harun, 2026-11-03, LF2022 gorivo, LF2020 teren). Provjera: gorivo i teren se po sha256
poklapaju sa zamrznutom referencom kod **20/20** požara, a početne FEDS maske su **po sadržaju
identične** maskama koje je ovaj računar upravo izgradio iz FEDS 2023 (20/20). Plan se ne mijenja; samo
je izvor fajlova ranija, provjerena gradnja. Naši djelimični folderi (samo maske) su u
`.local/backups/validation-masks-local-build-2026-12-17/`.

**Dopuna — priprema (2026-12-17, `prepare` u `.venv`, 20 s; nijedna politika nije pokrenuta):**
20/20 VALIDATION požara učitano; gorivo i teren se poklapaju s referencom 20/20. gridMET 2023
arhive imaju iste sha256 kao ranija gradnja (`38ec9385…`, `7ca76850…`, `55bedefb…`); vremenski fajl
`feds-episode-weather-validation-v1.json` ima sha256 `b8f166199a10d9310680394d1b67e0515f0896757a61edf39ca098331ea5326a`
(20 požara, 80 segmenata). Filter ≥ 500 ćelija prolazi **7 požara** (13 varijanti); 13 požara je ispod
praga (rast no-op vatre: medijan 232, 25–75 % 128–677, najviše 1.879 ćelija), navedeni su u manifestu.
7 ≥ 5, pa se **test radi** po planu. Urbani podskup je prazan (0 varijanti), pa urbanih poslova nema.
Kod 9 požara dio fronta leži na negorivoj ćeliji (bilježi se). Manifest
`reports/synthetic/task-052-real-validation-manifest.json` (sha256 `7a18e3ec…`, kod `65a6678`, config
`9698725d…`). Sljedeće: **jedna** ocjena (`run`, `rl-venv`, ~10–20 min).

**Dopuna — rezultat (2026-12-17, jedna ocjena, `run` u `rl-venv`, 3 radnika, 10 min; izvještaj
`reports/synthetic/task-052-real-validation-v1.json`, sha256 `eea8e779…`). Presuda: `not_worse` —
hibrid A nije lošiji od `downwind` u granici 2 pp.**
- *Glavni test:* A − `downwind` na B=2 = **−0,16 pp**, 95% [−0,67; +0,14]; donja granica −0,67 pp je
  iznad −2 pp, tehničke provjere prolaze (20/20 učitano, B=1 identitet tačan na svih 13 varijanti,
  0 nedozvoljenih akcija) i sigurnost je jednaka (razlika bliskih susreta 0 [0; 0], 0 izgubljenih
  jedinica). 7 požara: 2 bolja, 1 gori, 4 ista; po sjemenu −0,24 do +0,05 pp.
- *Drugi test („bolji"):* ne prolazi (p 1,0, prosjek < 0), pa se poboljšanje ne tvrdi.
- *Opisno:* spašeni udio je vrlo mali za sve politike: `downwind` 0,48 %, A 0,31 %, v3 sam 0,10 %,
  `sector0` 0,50 %, ostala pravila 0–0,08 %. B=4: A − `downwind` −0,11 pp [−0,47; +0,18]. A − v3 sam
  +0,21 pp (prvi potez po pravilu pomaže i ovdje). Urbani podskup prazan.
- *Tumačenje:* na novim stvarnim požarima (2023) zaključana politika radi tehnički ispravno, sigurno je
  i jednaka pravilu u unaprijed zapisanoj granici. Kao na TRAIN-u, linije u našem CA na ovim požarima
  spase malo, pa su razlike male; uzorak je 7 požara. Ništa se poslije ovog rezultata ne mijenja.
  Sljedeće: ADR-085 (TEST 2024, jednom, na kraju), uz odluku korisnika i tima.


## ADR-085 — Faza 6: TEST 2024, jednom i posljednji (TASK-052) (2026-12-17)

**Status:** prihvaćeno kao plan 2026-12-17, **prije** ijednog zapisa o požaru iz 2024, FEDS 2024 sloja,
LANDFIRE ulaza ili gridMET vrijednosti za 2024. Korisnik je izabrao: pitanje, granicu i pravilo za mali
uzorak **isto kao VALIDATION** (ADR-084); gorivo **LF2023**, uz zahtjev da se u izvještajima jasno kaže
zašto (da ne bi curile informacije); kohortu **po istim pravilima, bez gornje granice, uz provjeru** da
isti kod na 2023. tačno ponavlja VALIDATION kohortu. Plan je zamrznut u
`configs/frozen/task-052-real-test-v1.json` (sha256 `843e73ecbbf2e11b6ed0142859274340038fc76bd0157f764836664bc9bdcd64`).
TEST se ocjenjuje **jednom**, posljednji; poslije rezultata se ništa ne mijenja i nema drugog TEST runa.

**Razlog:** VALIDATION je dao presudu `not_worse` (ADR-084, dopune); protokol (ADR-078) na kraju
ocjenjuje TEST 2024 jednom, sa zaključanom politikom.

**Plan:**
1. **Sve kao faze 4 i 5:** isti v3 i P modeli (sha256), hibrid A, `downwind`, 8 pravila, v3 sam,
   urbani podskup; cijeli raster 256×256, vjetar 0,10, 2 varijante, filter ≥ 500 ćelija, S2 okruženje,
   iste mjere, statistika i pravilo sigurnosti. Bez treninga. Nova sol `TASK052-test`.
2. **Odluka (isto kao ADR-084):** neinferiornost: donja granica 95% intervala (bootstrap sjeme × požar)
   prosjeka po požarima (A − `downwind`) spašenog udjela na B=2 iznad **−2 pp**, tehničke provjere
   prolaze i sigurnost nije lošija → `not_worse`. Samo tada (fiksni redoslijed): `better` ako je
   sign-flip p < 0,05, prosjek ≥ 0 i donja granica > 0. Ako filter prođe **manje od 5 požara**, testa
   nema → `descriptive_only`. Ostale presude: `not_shown`, `failed_check`. Sve s istom težinom.
3. **Kohorta 2024 — ista pravila, bez gornje granice:** FPA-FOD (isti servis i izdanje
   FPA_FOD_20260615): godina 2024, ≥ 5.000 akri, 10 zapadnih država, MTBS ID, poznat datum i lokacija →
   spoj s FEDS 2024 (jedan jedini FEDS požar, `t_st` −1/+2 dana od otkrića, obod unutar 3 km u prvih
   24 h; nepromijenjena funkcija `_feds_crosswalk`) → pet uzastopnih 12-satnih stanja do +48 h →
   jedan zapis po FEDS požaru (najmanji `fod_id`). Svaki takav požar ulazi; broj se ne zna unaprijed i
   bilježi se u izvještaju kohorte i dopuni prije ulaza. Slučaj čije početno stanje ne stane u mapu
   256×256 × 180 m navodi se s razlogom i ne ocjenjuje (pravilo zapisano sada, prije podataka).
4. **Kapija ponovljivosti (prije ijednog zapisa iz 2024):** isti kod na 2023. mora dati (a) tačno 56
   redova VALIDATION okvira (isti `fod_id`, isti nazivi, države, datumi, ID-evi i MTBS ID; koordinate do
   1e-9 stepeni, jer ih servis vraća s drugim zaokruživanjem — provjereno 2026-12-17 na metapodacima:
   21 od 56 se razlikuje tek u 15. decimali) i (b) tačno 20 VALIDATION epizoda iz
   `feds-episode-cohort-v1.json` (isti `scenario_id` skup i iste reference evaluacije). Ako ne →
   stop i izvještaj korisniku; 2024. se ne otvara.
5. **Gorivo LF2023 — zašto (mora stajati u svakom izvještaju o TEST-u):** LANDFIRE LF2023 opisuje
   pejzaž do kraja 2023, dakle **prije** požara iz 2024. LF2024 se **ne koristi**, jer bi vjerovatno već
   sadržao same požare iz 2024 (izgorjele površine ponovo mapirane kao poremećeno gorivo), pa bi
   politika „vidjela" ishod po kojem se ocjenjuje — curenje informacije. LF2022 (VALIDATION) više ne
   postoji na servisu. Zato se izdanje goriva razlikuje od TRAIN (LF2016) i VALIDATION (LF2022); to je
   ograničenje, ne izbor napravljen po rezultatima. Teren: LF2020, kao ranije.
6. **FEDS 2024:** isto Zenodo izdanje (zapis 22921773) kao 2018/2019/2023; MD5 zakucani unaprijed:
   obod `d5508cd4b7c6ef7e839e62d1d1e990e6`, front `24eeea4f3f781bb848ce2330484b9b99`.
7. **Brava:** TEST je u kodu otvoren **samo** uz ovaj zamrznuti config (sha256 zakucan u
   `wildfire_rl.test_gate`); bez njega svaki korak (kohorta, FEDS, LANDFIRE, gridMET, učitavanje, runner)
   odbija `test`. TRAIN i VALIDATION fajlovi se ne mijenjaju; TEST ulazi idu u odvojene foldere
   (`.local/feds-simfire-cases-test2024`, `.local/gridmet/feds-episode-weather-test2024-v1.json`).
8. **Tehničke provjere:** svaki slučaj kohorte koji stane u mapu se učita i navede; B=1 identitet A
   prema `downwind`; 0 nedozvoljenih akcija. Slučaj čiji se ulazi ne mogu preuzeti je pala tehnička
   provjera, ne tiho izbacivanje.
9. **Uvijek prijavljeno:** kao ADR-084, plus opis kohorte (broj u FPA-FOD filteru, status FEDS spoja po
   zapisu, broj s pet stanja, duplikati, slučajevi koji ne staju u mapu).
10. **Ograničenja:** širenje je CA sa zamrznutom kalibracijom ADR-031, ne stvarno gašenje; drugo izdanje
    goriva (tačka 5); veličina kohorte nije poznata unaprijed, pa intervali mogu biti široki; „nije
    lošiji u granici 2 pp" je slabija tvrdnja od „jednak".

**Koraci:** testovi prije koda (brava, kapija ponovljivosti, graditelj kohorte, LF2023 za 2024, runner
za ADR-085) → kod → commit. Zatim iz korisnikovog terminala: (1) kapija ponovljivosti na 2023; samo ako
prođe: (2) FEDS 2024 slojevi (MD5), (3) kohorta 2024 → dopuna ovog ADR-a (broj požara, sha256
manifesta), (4) LANDFIRE LF2023 + LF2020 i gridMET 2024, uzorkovanje vremena, (5) `prepare` → dopuna,
(6) `run` **jednom** → dopuna s presudom.

**Kod i testovi (2026-12-17, prije ijednog podatka iz 2024; commit `d6a2ffc`):** `wildfire_rl.test_gate`
drži zakucan sha256 ovog configa, MD5 FEDS 2024, LF2023 servis i gridMET godine 2023–2025;
`require_test_plan` odbija nedostajući ili izmijenjen plan. Brava je ugrađena u FPA upit, FEDS putanje
i preuzimanje (2024 samo iz lokalnog fajla s MD5, nikad daljinski), LANDFIRE graditelj (gorivo po
splitu: LF2016 / LF2022 / LF2023; slučaj koji ne stane u mapu je naveden kao `does_not_fit_map`),
gridMET preuzimanje i uzorkovanje, učitavanje (`feds_simfire_setup`, `synthetic_real_cases`,
`real_cases`) i runner (`check_config` za ADR-085, `test_scope`, `check_cohort_report`). Izbor epizoda
je izdvojen u `select_full_48h_cases` i dijeli ga stari manifest i novi graditelj, pa je pravilo isto.
`tests/test_test2024_gate.py` (26) i 12 novih testova u `tests/test_real_cases.py` napisani su prije
koda; među njima i provjera da commitani crosswalk 2023 kroz novi graditelj daje tačno 20 VALIDATION
epizoda. Cijeli skup: 585 testova, 16 preskočenih (torch ili lokalni podaci), 1 poznati Windows pad
(`test_feds_crosswalk`, putanja).

**Dopuna — kapija ponovljivosti prošla (2026-12-17, prije ijednog zapisa iz 2024; commit `363d929`):**
`build_test2024_cohort.py replicate` (`.venv`, iz agentove sesije: čita samo 2023, nekoliko minuta).
FPA-FOD upit za 2023 daje **56 redova, identičnih** zamrznutom VALIDATION okviru (0 nedostaje, 0 viška,
0 razlika; najveća razlika koordinata 1,4e-14 stepeni). FEDS 2023 spoj: 20 jedinstvenih, 36 bez
kandidata; pet stanja i jedan zapis po FEDS požaru daju **tačno 20 VALIDATION epizoda** iz
`feds-episode-cohort-v1.json` (isti `scenario_id`, iste reference evaluacije; 0 duplikata). Izvještaj
`reports/real-fire-data/test2024-replication-2023-v1.json` (sha256 `a71e4b5d…`, `records_2024_read:
false`). FPA servis povremeno vraća HTTP 500 (i uvijek na `resultOffset` + `orderByFields`); graditelj
zato čita jednu stranu uz provjeru broja zapisa i ponavlja isti upit (upit i pravila su isti).
Kapija je prošla, pa se 2024. smije otvoriti po koracima 2–6.

**Dopuna — kohorta TEST 2024 (2026-12-17, korisnikov terminal, `.venv`; prije LANDFIRE i gridMET ulaza
i prije ijedne politike):** FEDS 2024 slojevi preuzeti, MD5 se slaže (obod `d5508cd4…`, 354.233.904 B;
front `24eeea4f…`, 94.044.592 B). FPA-FOD filter za 2024 daje **109** zapisa; FEDS spoj: **40**
jedinstvenih, 69 bez kandidata, 0 dvosmislenih; svih 40 ima pet 12-satnih stanja; 0 duplikata. Kohorta
ima **40 TEST požara** (OR 15, AZ 7, ID 6, NV 3, CA 2, UT 2, WA 2, CO 2, NM 1; početna stanja od
2024-04-22 do 2024-12-15, pa treba samo gridMET 2024). Manifest
`data/manifests/feds-episode-cohort-test2024-v1.json` sha256
`1aa371fb2e7dc45135d303563656bffc4614a6d201a04e1f30cc97cbab48396d`; izvještaj
`reports/real-fire-data/test2024-cohort-build-v1.json` (sha256 `2d5d1fb1…`, popis svih 109 zapisa sa
statusom spoja). Pravila, filter i broj se poslije ovoga ne mijenjaju. Sljedeće: provjera mape, LANDFIRE
LF2023 + LF2020, gridMET 2024, uzorkovanje vremena.

**Dopuna — provjera mape (2026-12-17, korisnikov terminal; prije ulaza i politika):** od 40 TEST požara
**39** staje u mapu 256×256 × 180 m. `fpa-fod-401530231-monkey-creek` ne staje: početni obod
(~2.949 ha, front ~31 km) prelazi istočnu ivicu mape za ~1,0 km. Po pravilu zapisanom prije podataka
(tačka 3) navodi se i ne ocjenjuje; mapa se ne siječe niti povećava. Izvještaj
`reports/real-fire-data/feds-simfire-grid-preflight-test2024-v1.json` (sha256 `447469ba…`, manifest
`1aa371fb…`). Tehnička provjera se odnosi na 39 požara koji staju.

**Dopuna — ulazi i priprema (2026-12-17; nijedna politika nije pokrenuta):** LANDFIRE LF2023 gorivo i
LF2020 teren provjereni za **39/39** požara koji staju u mapu (`feds-simfire-input-test-coverage-v1.json`,
sha256 `9adb2acb…`; Monkey Creek `does_not_fit_map`). gridMET 2024 arhive: th `e17044c7…`, vs
`b341fef1…`, fm100 `64603153…`; vremenski fajl `feds-episode-weather-test2024-v1.json` sha256
`131c89345dccbc8c8069908ddd70a9f4105ce4311918243e1a865ee68193accc` (39 požara, 156 segmenata).
`prepare` (`.venv`, 34 s): **39/39 učitano**, gorivo i teren 39/39 prema izvještaju pokrivenosti,
filter ≥ 500 ćelija prolazi **19 požara** (34 varijante); 19 ≥ 5, pa se **test radi**. Urbani
podskup: 2 varijante (1 požar). Manifest `reports/synthetic/task-052-real-test-manifest.json` (sha256
`0887f858…`, config `843e73ec…`). Prvi pokušaj `prepare` je pao prije ikakvog rezultata, jer
`build_real_episode` nije dobio plan (brava je ispravno odbila); ispravka `78244d9` samo prosljeđuje plan
i ne mijenja nijedan broj. Manifest bilježi `f97cf9d` kao HEAD jer je ispravka tada još bila
necommitana. Sljedeće: **jedna** ocjena (`run`, `rl-venv`).

**Dopuna — rezultat (2026-12-17, jedna ocjena, `run` u `rl-venv`, 3 radnika, 22 min; izvještaj
`reports/synthetic/task-052-real-test-v1.json`, sha256 `3ca7d64e…`, kod `b2ea12c`, config `843e73ec…`).
Presuda: `not_worse` — hibrid A nije lošiji od `downwind` u granici 2 pp; na TEST-u je u prosjeku
ispred svih politika.**
- *Glavni test:* A − `downwind` na B=2 = **+0,40 pp**, 95% [−0,11; +0,98]; donja granica je daleko
  iznad −2 pp, tehničke provjere prolaze (39/39 učitano, B=1 identitet tačan na svih 34 varijante,
  0 nedozvoljenih akcija), sigurnost nije lošija (razlika bliskih susreta −0,01 [−0,07; +0,03],
  0 izgubljenih jedinica). 19 požara: **10 boljih, 4 gora, 5 istih**; po sjemenu −0,19 do +0,77 pp.
- *Drugi test („bolji"):* p = 0,14 i donja granica < 0, pa se „bolji" formalno ne tvrdi.
- *Opisno:* spašeni udio na B=2: **A 2,03 %**, `downwind` 1,63 %, v3 sam 1,65 %, najbolje pravilo
  `sector2` 1,74 %, ostala 0,10–1,74 %. B=4: A − `downwind` +0,47 pp [−0,05; +1,10] (12/4/3).
  A − v3 sam +0,38 pp. Urbani podskup (1 požar, 2 varijante): gubitak zone P 98,2 %, `toward_zone`
  98,5 %, `downwind` 100 %.
- *Tumačenje:* na 2024, koju projekat nikad prije nije otvorio, zaključana politika bez treninga na
  stvarnim požarima radi tehnički ispravno, sigurno je i nije lošija od pravila; smjer razlike je u
  njenu korist (10 od 14 požara s razlikom), ali uzorak od 19 požara ne dozvoljava tvrdnju „bolja".
  Gorivo je LF2023 (prije događaja; LF2024 bi vjerovatno sadržao same požare iz 2024 — curenje).
  Ništa se poslije ovog rezultata ne mijenja; drugog TEST runa nema.
