---
type: Experiment Plan
title: "TASK-048 faza B — poređenje tri varijante kontrole linije i odluka o platformi"
description: "Preregistrovano poređenje opcija (a) dispatch, (b) gradnja kroz vrijeme i (c) usklađivanje iz ADR-063 na istim sintetičkim požarima; plan, rezultat i odluka."
status: draft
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

## Rezultat

Upisuje se poslije pokretanja, bez izmjene plana iznad.
