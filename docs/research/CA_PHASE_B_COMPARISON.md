---
type: Experiment Plan
title: "TASK-048 faza B — poređenje tri varijante kontrole linije i odluka o platformi"
description: "Preregistrovano poređenje opcija (a) dispatch, (b) gradnja kroz vrijeme i (c) usklađivanje iz ADR-063 na istim sintetičkim požarima; plan, rezultat i odluka."
status: stable
sources:
  - resource: /configs/frozen/ca-phase-b-comparison-v1.json
  - resource: /src/wildfire_rl/ca_phase_b.py
  - resource: /tests/test_ca_phase_b.py
  - resource: /scripts/run_ca_phase_b_comparison.py
  - resource: /docs/research/CA_CONTROL_PARITY.md
---
# TASK-048 faza B: koju varijantu kontrole linije nosi studija budžeta

## Plan prije ishoda — 2026-12-06, ADR-064

### Pitanje

[ADR-063](../specs/DECISION_RECORDS.md) je ostavio timu tri opcije za fazu B:
- **(a)** budžetski režim u native CA: ekipe se šalju, putuju i grade;
- **(b)** bridge linija koja se gradi kroz vrijeme;
- **(c)** usklađivanje urbanog goriva, vjetra, izreza i seeda (P-10–P-13).

Korisnik je tražio da se sve tri isprobaju i da se odluka donese na osnovu mjerenja, ne
procjene. Konkretna pitanja:
1. Koja varijanta treba nositi studiju prilagodbe budžetu (glavno pitanje predmeta)?
2. Koji redovi usklađivanja iz (c) su materijalno potrebni?

### Šta je implementirano

Implementacija je u [`ca_phase_b.py`](../../src/wildfire_rl/ca_phase_b.py) i
[testovima](../../tests/test_ca_phase_b.py). Modul je opt-in: postojeći `CABridgeEnv`,
`SyntheticSuppressionEnv` i svi zaključani rezultati su nepromijenjeni.

Sve varijante dijele isti slučaj:
- isti teren 256×256;
- isti početak;
- isto satno vrijeme;
- isti seed širenja (zajednički slučajni brojevi, CRN);
- isti horizont 48 h + 12 h repa;
- istu metriku.

To je opcija (c) primijenjena u konstrukciji eksperimenta.

| Varijanta | Uloga | Šta znači jedna budžetska jedinica |
|---|---|---|
| `instant` | referenca, sadašnji bridge | linija od ~1,26 km odmah, 2 ćelije ispred vodeće ćelije fronta |
| `timed` | opcija **(b)** | ista geometrija linije, ali je gradi jedna ekipa od 20 ljudi NWCG brzinom tokom smjene od 12 h; bez putovanja; udaljenost 4 ćelije |
| `timed_s2` | sekundarna | (b) na bridge udaljenosti od 2 ćelije, samo da se izmjeri efekat udaljenosti |
| `dispatch` | opcija **(a)** | jedna native ekipa za smjenu od 12 h: dolazi na native staging udaljenost, putuje, gradi native brzinom i povlači se po native LCES pravilu; udaljenost 4 ćelije |

Odluke su u 0, 12, 24 i 36 h. Budžet B ∈ {1, 2, 4} smjene. B=4 znači smjenu na svakoj
odluci.

**Provjere koje su prethodile mjerenju** (19 testova):
- `instant` daje **bit-identične** maske linije i izgorjelog kao spojeni `CABridgeEnv`;
- no-op je identičan u našem i native putu (CRN);
- B=0 je no-op u svakoj varijanti;
- `timed` ne gradi brže od jedne ekipe;
- dispatch ekipa putuje, gradi i završava smjenu.

### Dizajnerske odluke prije mjerenja (i zašto)

1. **Udaljenost 4 ćelije za (a) i (b).**
   - *Činjenica:* native ekipa se automatski povlači kad je vatra na 2 ćelije
     (`RETREAT_RADIUS=2`), a bridge postavlja liniju 2 ćelije ispred fronta.
   - *Posljedica:* stvarna ekipa ne može graditi na bridge udaljenosti. Za poštenu
     usporedbu (a) i (b) obje koriste 4 ćelije. Efekat udaljenosti se mjeri odvojeno kroz
     `timed_s2`.
2. **Vođa ekipe svakih 2 min u (a).**
   - *Činjenica:* native akcija traje cijeli sat, a ekipa za sat pređe ~16 ćelija.
   - *Posljedica:* fiksna satna naredba stalno preleti cilj. Skriptovani „vođa“ zato bira
     akciju svaki podkorak. Kretanje, gradnja i povlačenje ostaju native fizika.
3. **Ponovno sidrenje u istom sektoru za (a) i (b).**
   - Kad je cilj iscrpljen (izgrađen ili izgorio), linija se ponovo postavlja prema
     trenutnom frontu u istom sektoru, najviše jednom na sat.
   - Jedinica budžeta je tako „12 h rada jedne ekipe u izabranom sektoru“, isto u obje
     varijante.
   - Bez ovoga ekipa koja stigne kasno ne bi imala šta raditi, pa bi rezultat mjerio
     tehnički detalj, a ne koncept.

Sve tri odluke su donesene na osnovu tehničkih testova i tragova kretanja jedne ekipe na
fixtureu. Nijedna nije donesena na osnovu ishoda eksperimenta.

### Podaci, uzorak i resursi

- **Podaci:** samo proceduralni sintetički požari iz native generatora, s vjetrom 0,1
  (vrijednost iz zamrznutog SimFire gatea i CA growth audita na bridgeu). Na ovom računaru
  nema FEDS ulaza; VALIDATION i TEST 2024 su zatvoreni.
- **Seedovi:** 60 analiziranih (70000–70059) i 3 pilot seeda (69990–69992). Ne preklapaju se
  s ranije korištenim sintetičkim seedovima 0–255 ni s trening rasponom ≥ 1.000.000.
- **Pilot:** samo za mjerenje vremena; ishodi nisu analizirani. Pokazao je ~100 s po
  slučaju na jednom radniku: dispatch 48 s, instant, timed i timed_s2 po ~14–15 s. Zato je
  uzorak prije zamrzavanja povećan sa 40 na 60.
- **Resursi:** 3 radnika plus koordinator, niži prioritet procesa, 1 nit po procesu, bez
  plaćenog računanja.
- **Veličina:** 60 slučajeva × 4 varijante × 3 budžeta × 9 politika = 6.480 epizoda, plus
  5 no-op osjetljivosti po slučaju.

### Politike

- 8 fiksnih sektora: svaka odluka bira isti sektor dok ima budžeta, ako je legalan;
- `downwind`: sektor najbliži smjeru vjetra (vjetar iz prethodnog sata), uz rezervni
  sljedeći najbliži legalni sektor.

Nema učenja. Ovo mjeri **okruženje**, ne agenta.

### Metrike i pravilo odluke

Zamrznuto u [configs/frozen/ca-phase-b-comparison-v1.json](../../configs/frozen/ca-phase-b-comparison-v1.json).

Ishod po epizodi je udio spašenih ćelija s naplatom linije: (no-op nove ćelije − naplaćena
šteta agenta) / no-op nove ćelije. Mjeri se na 60 h, netežinski.

| Oznaka | Metrika | Zašto |
|---|---|---|
| M0 | prosjek per-case najbolje politike (oracle) na B=1 | može li intervencija uopće nešto promijeniti |
| M1 | `downwind`(B=4) − `downwind`(B=1), upareno, 95% bootstrap po slučajevima | **reaguje li ishod na budžet**; bez toga nema studije budžeta |
| M2 | headroom: prosjek per-case najboljeg sektora − najbolji jedinstveni sektor, B=1 | koliko prostora ima politika koja bira sektor prema stanju požara |
| M3 | odnos varijacije unutar slučaja i između slučajeva | jačina signala za učenje (problem iz TASK-044) |
| M4 | medijan sekundi po epizodi | cijena treninga |
| M5 | izgubljene jedinice i bliski susreti (dispatch) | sigurnost, samo se prijavljuje |
| M6 | ćelije linije po smjeni | fizička plauzibilnost |

**Pravilo:**
- Varijanta je **prihvatljiva** ako donja granica M1 > 0 i M0 ≥ 1 procentni poen.
- Među prihvatljivim novim varijantama (`timed`, `dispatch`) bira se **dispatch** ako je
  njegov headroom ≥ 50% najboljeg prihvatljivog i ako je najviše 20× sporiji od `instant`.
  Razlog: (a) je najrealniji model intervencije, što je profesor tražio.
- Inače se bira prihvatljiva nova varijanta s najvećim headroomom.
- Ako nijedna nova nije prihvatljiva, ostaje `instant`, ako je on prihvatljiv; inače „nijedna“.

**Usklađivanje (c):** red P-10 (izrez 128), P-11 (urbano kao negorivo), P-12 (vjetar ×3) ili
P-13 (drugi seed) proglašava se potrebnim ako medijan relativne promjene no-op rasta u
odnosu na usklađeni slučaj iznosi ≥ 10%.

### Granice plana

- Sintetički požari nisu stvarni požari. Ovo odlučuje dizajn okruženja, ne efekat na terenu.
- Vođa ekipe i ponovno sidrenje su skriptovane pretpostavke, iste za sve politike.
- Sintetički uzorak nije reprezentativan za FEDS kohortu. Prvi stvarni TRAIN pilot traži
  ulaze s Harunovog računara i novi preregistrovani plan.

## Operativna dopuna tokom pokretanja (prije analize)

Prvo pokretanje je stalo na 32. slučaju. Seed 70033 ni u 16 pokušaja nije dao požar s
unaprijed zadanih 30 ćelija no-op rasta, pa je generator bacio grešku.

Pravilo dodano prije ijedne analize (commit `8aaaa76`): takav seed se **isključuje i
bilježi**, a zamjenski seed se ne dodaje. Pravilo zavisi samo od no-op rasta, ne od ishoda
politika. Pokretanje je nastavljeno nad istim zapisom plana (provjera hash-a `4b387863…`);
31 već sačuvan slučaj je ponovo iskorišten bez promjene.

## Rezultat — 2026-12-06, ADR-065

[Kompaktan izvještaj sa svim slučajevima](../../reports/synthetic/ca-phase-b-comparison-v1.json)
(kod `8aaaa76`, plan `4b387863…`):
- **59 slučajeva**, 6.372 epizode; 1 seed isključen (70033);
- ukupno ~100 CPU-minuta, 3 radnika, medijan 95 s po slučaju;
- no-op rast: medijan 110 ćelija (min 30, max 4.772). Ovo su uglavnom **mali požari**.

### Glavne metrike (udio spašenog s naplatom linije; 1 pp = 0,01)

| Metrika | `instant` (referenca) | `timed` (b) | `dispatch` (a) | `timed_s2` (sekundarna) |
|---|---:|---:|---:|---:|
| M0 oracle, B=1 | 45,6% | 19,9% | 10,8% | 36,8% |
| Najbolji fiksni sektor, B=1 | 22,1% | 7,1% | 2,8% | 16,1% |
| `downwind`, B=1 / 2 / 4 | 17,9 / 19,7 / 22,7% | 9,1 / 10,1 / 10,9% | 4,6 / 4,8 / 5,8% | 13,4 / 14,6 / 16,4% |
| **M1** `downwind` B4−B1 [95% CI] | +4,8 pp [1,8; 8,2] | **+1,7 pp [0,1; 3,8]** | +1,2 pp **[−0,04; 3,0]** | +3,0 pp [0,7; 5,8] |
| **M2** headroom B=1 | 23,5 pp | 12,8 pp | 8,1 pp | 20,7 pp |
| M3 varijacija unutar / između slučajeva | 1,73 | 1,47 | 1,19 | 1,54 |
| M4 sekundi po epizodi (medijan) | 0,52 | 0,52 | 1,50 | 0,53 |
| M5 izgubljene jedinice / bliski susreti | — | — | 0 / 153 | — |
| M6 ćelija linije po smjeni | 8,0 | 11,7 | 5,9 | 11,3 |
| **Prihvatljiva po pravilu** | da | **da** | **ne** | (nije kandidat) |

### Primjena pravila (mehanički, bez izmjene)

1. Prihvatljive nove varijante: samo `timed`. `dispatch` pada na M1, jer donja granica
   iznosi −0,04 pp, dakle tijesno ispod nule.
2. Pravilo bi dispatch izabralo samo da je prihvatljiv; njegov headroom je 63% od `timed`.
   Pošto nije prihvatljiv, bira se prihvatljiva nova varijanta s najvećim headroomom.
3. **Izbor: `timed`, odnosno opcija (b).** Izvještaj: `"choice": "timed"`, `"reason":
   "largest headroom among eligible new modes"`.

*Dopuna 2026-12-07 (review):* pravilo je primijenjeno tačno, ali je odlučilo na granici.
`dispatch` je ispao zbog donje granice M1 od −0,04 pp. Da je ta granica bila iznad nule,
pravilo bi izabralo `dispatch` (headroom 63% od `timed`, a prag je 50%). Na ovom uzorku
`timed` i `dispatch` zato nisu razdvojivi; izbor je posljedica unaprijed zapisanog pravila,
a ne dokaz da je `timed` bolja platforma. Test `test_phase_b_choice_turned_on_dispatch_eligibility`
to pinuje na brojkama iz izvještaja.

### Usklađivanje (opcija c), red po red

| Red | Varijanta | Medijan relativne promjene no-op rasta | Potrebno po pravilu (≥10%) | Tumačenje |
|---|---|---:|---|---|
| P-12 vjetar | ×3 (0,3 naspram 0,1) | 566% | **da** | Isti požar raste višestruko više; dva faktora vjetra za isti stvarni požar nisu prihvatljiva. 4 slučaja dodiruju rub. |
| P-13 seed | drugi seed širenja | 54% | **da** | Sam slučajni seed mijenja rast za polovinu. Poređenja bez CRN-a su vrlo bučna, pa paritet traži isti seed. |
| P-10 izrez | 128 naspram 256 | 47% | **da** | Rub nije dodirnut ni u jednom slučaju. Promjena dolazi od drugih slučajnih brojeva, jer CA indeksira slučajne brojeve po ćeliji (`synthetic_ca.py:304`). Ovaj red je zato praktično isti problem kao P-13. Čisti efekat veličine mape nije izolovan. |
| P-11 urbano | 91 → negorivo | 0% | **ne** | U 45 slučajeva s urbanim ćelijama no-op vatra ih nikad nije dosegla. Za rast vatre ovdje nebitno; za TASK-007 (zaštita naselja) i dalje definicijski bitno. |

### Šta rezultat znači (tumačenje, ne dio pravila)

- **Realnija intervencija smanjuje uticaj linije:**
  - instant spašava do 45,6% (oracle), timed 19,9%, dispatch 10,8%;
  - trenutna linija na 2 ćelije je optimistična: dio prednosti bridgea dolazi iz toga što
    se linija pojavi odmah;
  - `timed_s2` (36,8%) pokazuje da veći dio razlike instant–timed dolazi od udaljenosti
    (2 naspram 4 ćelije), a manji od samog vremena gradnje.
- **Budžet slabo mijenja ishod u svim varijantama:**
  - oracle B4−B1 je mali: instant +2,8 pp, timed +0,5 pp, dispatch +2,3 pp;
  - na ovim malim požarima prva linija nosi većinu efekta.

  To je važan nalaz za glavno pitanje predmeta. Studiju budžeta treba raditi na većim
  požarima ili s politikom koja budžet koristi u različitim sektorima. Ponavljanje istog
  sektora ga slabo iskorištava.
- **Prostor za izbor sektora postoji na istom seedu:**
  - headroom u `timed` je 12,8 pp: najbolji sektor po požaru je mnogo bolji od jednog
    pravila za sve;
  - *dopuna 2026-12-07 (review):* najbolji sektor je izabran i ocijenjen na istoj realizaciji
    požara, pa je headroom gornja granica, a ne dokaz naučivog prostora. TASK-053 (PR #29)
    to mjeri na drugom seedu širenja: najbolji B=1 sektor spašava 28,2% na istom seedu, a
    2,8% na drugom;
  - u udjelima je varijacija između sektora unutar požara veća od varijacije između požara
    (M3 > 1);
  - TASK-044 (arhiva `codex/separate-clip-pilot` @ `c4062a84`) je na stvarnim startovima
    mjerio u apsolutnim jedinicama i našao suprotno, pa ova dva broja nisu direktno
    uporediva. Normalizacija po no-opu je upravo ono što smanjuje razlike između požara.
- **Dispatch je tijesno drugi.**
  - Ima realne sigurnosne događaje (153 bliska susreta, 0 gubitaka) i košta ~3× više.
  - Ostaje razvojni kandidat za kasniju verziju, ali po pravilu nije izabran.

### Dopuna 2026-12-07: radno vrijeme `timed` ekipe (dijagnostika reviewa, opisno)

U zamrznutom `_run_line` (`timed`) ekipa dobija 2 minute rada u svakom podkoraku smjene, i
dok čeka novo sidrenje ili nema gradive ćelije. Ušteđene minute potroši kasnije, ukupno
najviše 12 h rada po smjeni. Plan ADR-064 ovaj detalj nije zapisao.
[`diagnose_timed_idle_carryover.py`](../../scripts/diagnose_timed_idle_carryover.py) ga poredi
s varijantom u kojoj se neiskorištene minute gube. Poređenje koristi iste požare, seedove i 9
fiksnih politika, za B ∈ {1, 2, 4}. Kopija runnera je na svakoj epizodi provjerena bit za bit
protiv zamrznutog. Ovo nije preregistrovan eksperiment i ne mijenja ishod ADR-065
([izvještaj](../../reports/synthetic/timed-idle-carryover-diagnostic-v1.json), commit
`4189a18`, 3 radnika, ~33 min).

| | Faza B (59 požara) | TASK-053 (36 većih požara) |
|---|---:|---:|
| Promijenjene epizode, B=1 / 2 / 4 (od 531, odnosno 324) | 16 / 26 / 39 | 21 / 34 / 56 |
| Prosječna promjena, B=1 / 2 / 4 (pp, „čuva“ − „gubi“) | −0,05 / −0,004 / −0,02 | +0,05 / +0,31 / +0,18 |
| Najveća promjena jedne epizode (pp) | −12,1 / +9,4 | −4,4 / +35,5 |
| Oracle B=1, „čuva“ naspram „gubi“ | 19,9% / 20,1% | 28,2% / 27,9% |
| Neiskorištene minute po smjeni, B=1 / 4 | 55 / 111 | 26 / 40 |
| `downwind` B4−B1, „čuva“ (zamrznuto) | +1,7 pp [+0,12; +3,8] | +7,7 pp [+3,2; +13,0] |
| `downwind` B4−B1, „gubi“ | +1,6 pp **[−0,17; +3,7]** | +7,4 pp [+3,1; +12,4] |

Tumačenje:
- **Prosjeci se gotovo ne mijenjaju**, ali pojedine epizode da: do 35 pp na većim požarima.
- **Prihvatljivost `timed` u fazi B zavisi od ovog detalja.** S „čuva“ je donja granica M1
  +0,12 pp; s „gubi“ je −0,17 pp. U tom slučaju ni `timed` ni `dispatch` ne bi bili
  prihvatljivi, pa bi pravilo ADR-064 zadržalo `instant`. Izbor `timed` zato stoji na dvije
  tijesne granice: ovoj i granici `dispatch` (−0,04 pp).
- **Na većim požarima zaključak ostaje:** `downwind` reaguje na budžet u obje varijante.
- Zamrznuti runner, ADR-065 i TASK-053 se ne mijenjaju. Okruženje `timed` (TASK-050) je
  bit-identično runneru, pa nosi isto ponašanje. Da li ga zadržati radi pariteta s ADR-065/068
  ili promijeniti prije učenja, odluka je za preregistraciju TASK-051.

### Granice

- Sintetički požari, mapa 256×256, vjetar 0,1, mali požari (medijan 110 ćelija). Ovo nije
  FEDS kohorta ni stvarni požar.
- Fiksne politike, bez učenja: headroom je gornja granica onoga što selektor sektora može
  dobiti, a ne dokaz da ga RL dostiže.
- Vođa ekipe i ponovno sidrenje su skriptovane pretpostavke.
- Statistika je opisna, 95% bootstrap po slučajevima. Nema korekcije za više poređenja.
