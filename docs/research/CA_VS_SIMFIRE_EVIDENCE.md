---
type: Experiment Plan
title: "TASK-056 — CA naspram SimFire-a prema stvarnim FEDS požarima: postojeći dokazi i plan poštenog mjerenja"
description: "Šta repo već zna o tome koji simulator bolje prati stvarni rast požara (arhiva ADR-046/048, SimFire gate ADR-031), uz ograde, i prijedlog novog TRAIN-only mjerenja s preflightom na Windows računaru."
status: draft
sources:
  - resource: /docs/specs/DECISION_RECORDS.md
  - resource: /reports/real-fire-data/feds-simfire-train-growth-gate-v1.json
  - resource: /src/wildfire_rl/feds_spread_metrics.py
  - resource: /scripts/build_feds_simfire_inputs.py
  - resource: /requirements/simfire-macos-arm64-py39.freeze.txt
---
# CA naspram SimFire-a: šta znamo i kako to pošteno izmjeriti (TASK-056)

Stanje 2026-12-07. Pitanje kolege: **da li je sintetički CA bolji simulator od SimFire-a?**
„Bolji“ ovdje znači: bliže prati kako stvarni požari rastu (FEDS satelitski obodi). Ne znači
da je fizički tačan.

## 1. Postojeći dokazi

### Direktno poređenje na istim stvarnim požarima (arhiva, važeće)

Arhiva `codex/separate-clip-pilot` @ `c4062a84`, poslije ispravke vremena (ADR-029/030), pa nije
pogođena gridMET greškom. Oba simulatora počinju iz istog stvarnog FEDS oboda, bez gašenja, na
istoj mapi 256×256 (180 m), 48 h, s faktorom vjetra 0,10. SimFire je u zamrznutoj postavci iz
ADR-031 (WAF 0,10 / ROS 1,0); CA je ista CA fizika koju koristi i `dispatch` platforma.

**ADR-048 (TASK-042), 61 TRAIN požar, 57 sa stvarnim rastom, 48 h** — najjači postojeći dokaz:

| | Stvarno (FEDS) | SimFire | CA |
|---|---:|---:|---:|
| Prosječna nova površina | 2.627 ha | 7.184 ha | 1.648 ha |
| Prosječna apsolutna greška nove površine | — | 6.642 ha | **2.132 ha** (−68%) |
| IoU nove površine (preklapanje, 0–1) | — | 0,087 | **0,126** |

- Razlika CA − SimFire (upareno po požaru, bootstrap): IoU **+0,039 [+0,009; +0,070]**,
  greška **−4.510 ha [−6.857; −2.414]**. Oba intervala isključuju nulu.
- CA je bolji po površini na 42 od 61 požara, a po IoU na 37 od 57.
- Na 4 požara koja stvarno nisu rasla oba prerastaju (SimFire 9.456 ha, CA 3.148 ha lažnog rasta).
  Na skoro zaustavljenom Goldstoneu CA je lošiji (308 naspram 26 ha).

**ADR-046 (TASK-041), prvih 16 od tih požara:** isti smjer (greška 9.736 naspram 1.318 ha,
IoU 0,103 naspram 0,160), ali interval IoU razlike uključuje nulu.

### Samo SimFire prema FEDS-u (ADR-031, važeće, na `main`-u)

- SimFire gate na 82 rastuća TRAIN požara: IoU rasta 0,0958 naspram 0,0258 za jednostavnu
  elipsu. VALIDATION, ocijenjen jednom: 0,0983 naspram 0,0278.
- Ista postavka na rastućim požarima raste 1,8× previše, a na 16 nerastućih dodaje ~8.976 ha
  lažnog rasta do +48 h.
  Greška cijele površine je 4.120 ha, a „ništa se ne mijenja“ (perzistencija) daje 2.371 ha.

### Nevažeće (ne citirati)

- ADR-022–024 (SimFire screen) i ADR-028 (CA na stvarnim slučajevima): ADR-029 ih je poništio
  zbog gridMET greške (požari su dobijali tuđe vrijeme).
- Rezultati politika (ADR-060/062, „CA 14% spašeno naspram SimFire 2%“) **nisu** dokaz o
  simulatoru. Mjere koliko politika spašava unutar svakog simulatora, ne koliko je simulator
  blizu stvarnosti.

### Ograde (zašto ovo još nije dovoljan dokaz)

1. **SimFire postavka nije neutralna.** WAF 0,10 je izabran kao najveći WAF bez dodira s
   rubom, s najboljim IoU rasta (0,0958), iako SimFire tada previše raste. Grid ADR-031 (svih
   98 TRAIN, greška **cijele** površine) pokazuje kompromis:
   - WAF 0–0,01: greška ~2.343–2.348 ha, ali IoU rasta pada na 0,055–0,057;
   - WAF 0,10: greška 4.120 ha, IoU 0,0958.
   
   To je druga metrika i drugi uzorak od ADR-048 (greška **nove** površine na 61 požaru), pa
   brojke nisu direktno uporedive. Ipak sugerišu da bi SimFire s niskim WAF-om smanjio razliku
   u površini, a CA bi vjerovatno zadržao ili povećao prednost u preklapanju. CA protiv
   SimFire-a s niskim WAF-om nikad nije poređen.
2. **Nema nezavisnog testa.** Svih 61 požar je iz TRAIN-a, istog koji je korišten za gate.
3. **Apsolutno preklapanje je nisko** (IoU oko 0,13). Oba simulatora su daleko od tačnog
   predviđanja oboda.
4. Rezultat je samo u arhivi; izvještaji (`expanded-observed-growth-v1.json`) nisu na `main`-u.
5. Ovo nije fizička validacija ni dokaz o gašenju.

**Pošten kratak odgovor danas:** na 61 stvarnom TRAIN požaru CA bliže prati stvarnu novu
površinu i malo bolje preklapanje nego SimFire u postavci koju projekat koristi. Da li bi tako
bilo i protiv bolje podešenog SimFire-a, nije mjereno.

## 2. Plan poštenog mjerenja (TASK-056, prijedlog, nije zamrznut)

**Pitanje:** na istim stvarnim TRAIN početcima, koji model bliže prati FEDS rast u 12, 24, 36
i 48 h?

**Modeli** (svi bez gašenja, isti početak, mapa i vrijeme):
1. CA kao u `dispatch` platformi (vjetar 0,10, 256×256, isti CRN seed i raster, ADR-065);
2. SimFire, zamrznuta postavka WAF 0,10 / ROS 1,0;
3. SimFire s niskim WAF-om, radi pravednosti; vrijednost se bira **prije** ishoda iz
   postojećeg ADR-031 grid izvještaja;
4. reference: perzistencija (ništa ne raste) i elipsa niz vjetar.

**Metrike** (postojeće funkcije u `feds_spread_metrics.py`):
- primarno: IoU nove površine i apsolutna greška nove površine u 48 h;
- sekundarno: isto u 12, 24 i 36 h, te podgrupe rastućih i nerastućih požara.

**Statistika:** upareno po požaru, bootstrap 10.000; primarno CA − SimFire (niski WAF) i CA −
SimFire (zamrznuto); Holm preko dva primarna testa; uvijek medijan i broj boljih i lošijih
požara.

**Uzorak:** samo TRAIN. Prvo istih 61 kompatibilnih požara (radi poređenja s ADR-048), pa
svih 98 ako ih CA builder pokriva. VALIDATION i TEST 2024 se ne otvaraju.

**Kod koji se ponovo koristi:**
- `observed_growth_audit.py`, `expanded_growth_audit.py` i
  `scripts/audit_expanded_observed_growth.py` (predict/score, backend `simfire` ili `ca`) se
  kopiraju iz arhive `c4062a84`; arhivska grana se ne spaja;
- `feds_spread_metrics.growth_overlap_metrics`;
- `run_feds_noop_episode.load_observed_timeline`.

**Veza s TASK-052:** i ovo mjerenje i TASK-052 traže iste FEDS ulaze, a TASK-052 traži i
adapter FEDS → `ca_phase_b.LineCase`, koji još ne postoji. Isti preuzeti ulazi služe za oba.

## 3. Preflight na Windows računaru (2026-12-07, bez ishoda simulacije)

Podaci ne moraju biti s Harunovog računara. On ih ima jer ih je već preuzeo, a svi su javni
i mogu se ponovo izgraditi skriptama iz repoa. Repo čuva SHA-256 i MD5, pa se može provjeriti da
su ulazi isti kao kod njega.

| Ulaz | Izvor | Veličina (HEAD zahtjev) |
|---|---|---:|
| FEDS obodi i aktivne linije, 2018, 2019 i 2023 | Zenodo zapis 22921773 (`feds_<godina>_lf_<sloj>.fgb`) | ~1,56 GB (6 fajlova, 97–445 MB) |
| gridMET `th`, `vs`, `fm100` za iste godine | northwestknowledge.net (9 NetCDF fajlova) | ~0,67 GB |
| LANDFIRE gorivo (FBFM13) i visina, 256×256 po požaru | lfps.usgs.gov ImageServer (servis odgovara, HTTP 200) | mali isječci po požaru |
| Lista slučajeva (98 TRAIN) | već u repou (`data/manifests/feds-episode-cohort-v1.json`) | — |

Ukupno oko 2,3 GB; na disku je slobodno ~100 GB.

**Šta fali na ovom računaru:**
- paket `requests` za preuzimanje (nije u `.venv`);
- **SimFire:** traži Python 3.9, a ovdje je samo 3.11. Provjera paketa iz macOS freeza za
  Windows i Python 3.9 (`pip install --dry-run`, samo binarni paketi): sve zavisnosti imaju gotov
  Windows paket osim dvije:
  - `noise` 1.2.2: C ekstenzija, traži Microsoft C++ Build Tools;
  - `svglib` 1.5.1: čisti Python, instalira se iz izvora.
  
  Dakle, SimFire na Windowsu je izvodljiv uz Python 3.9 i Build Tools, ali još nije
  instaliran ni testiran. Rezerva je Harunov macOS venv.
- CA dio ne treba SimFire i radi s postojećim paketima.

**Napomena za builder:** `build_feds_simfire_inputs.py --preflight` piše u commitovani
izvještaj i čita i VALIDATION geometrije. Za TASK-056 ga treba pokretati samo na TRAIN listi i
s izlazom u `.local/`.

## 4. Redoslijed (svaki korak tek uz odobrenje)

1. Tim odobrava ovaj plan; niski WAF se bira iz postojećeg grid izvještaja.
2. Okruženje: `.local/data-venv` s `requests` i geo paketima; Python 3.9 s Build Tools za
   SimFire, ili Harunov venv.
3. Preuzimanje TRAIN ulaza (~2,3 GB) i provjera hashova protiv izvještaja u repou.
4. Testovi i kopirani audit kod, zatim zamrznut plan (JSON i ADR), pa run i izvještaj.
