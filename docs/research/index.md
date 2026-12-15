# Istraživanje i podaci

## Podgrupe

- [Pregled 2026-11-11: literatura i dijagnoza](review-2026-11-11/index.md) - Research Review, odgovori na pet pitanja nakon ADR-032 i plan

## Dokumenti

- [TASK-051 plan](TASK_051_PLAN.md) - ADR-071/072 (zamrznuto 2026-12-08): ciljevi C1–C3, uzorak, učenik, statistika, timing pilot i računanje na `dispatch` platformi.
- [TASK-051 dijagnoza](TASK_051_DIAGNOSIS.md) - 2026-12-09: zašto PPO ne nadmašuje slučajni izbor (ekipe grade ~4 ćelije linije, ishod određuje neopaženi seed širenja).
- [TASK-051 tačka povratka v2](TASK_051_RESTORE_V2.md) - 2026-12-09: kako se vratiti na stanje u kojem agent dostiže `downwind` (tag `task051-v2-downwind-level`, checkpointi, komande).
- [TASK-051 analiza gubitaka](TASK_051_LOSS_ANALYSIS.md) - 2026-12-12, opisno: agent gubi na rijetkim požarima gdje `downwind` pogađa tačno; prvu jedinicu u 75% slučajeva šalje u drugi, najčešće susjedni sektor.
- [TASK-051 historija](TASK_051_HISTORY.md) - 2026-12-12: hronološki zapis cijelog TASK-051, pozitivni i negativni rezultati, korišteno i nekorišteno, bugovi i lekcije.
- [Završni izvještaj, sintetički dio](FINAL_REPORT_SYNTHETIC.md) - TASK-009, 2026-12-13: cijela priča ADR-071–080 (v1 → v3, provjera signala, test 1, analiza gubitaka, hibrid A i dotrening B na T2), grafikoni u `reports/figures/`, poster i ograde.
- [Program završne faze](FINAL_PHASE_PLAN.md) - 2026-12-15: stvarni TRAIN, VALIDATION i TEST 2024 korak po korak, odluke D1–D6, raspored i rizici; PDF u `reports/figures/final-phase-plan.pdf`.
- [Šta je ostalo i od čega zavisi](PROJECT_REMAINING_WORK.md) - 2026-12-13: početni plan, odgovori na RQ-001/RQ-002, faze 4–6 i njihovi uslovi, TASK-007 (zašto nije rađen, opcije), administracija; PDF u `reports/figures/project-remaining-work.pdf`.
- [Plan poslije TASK-051](ROADMAP_AFTER_TASK051.md) - ADR-078, stanje faza ažurirano 2026-12-13 (faze 1, 2a, 2b završene; ADR-079/080: hibrid A i dotrening B na T2 ne prolaze prag, opisno bolji na 57–63% požara): faze A → B → sinteza → stvarni TRAIN → VALIDATION → TEST 2024, s uslovima prelaska; test skupovi od 187 požara.
- [Izbor platforme](PLATFORM_CHOICE.md) - TASK-055/ADR-070: sva mjerenja `timed` naspram `dispatch` i razlog za `dispatch`.
- [CA naspram SimFire-a](CA_VS_SIMFIRE_EVIDENCE.md) - TASK-056: postojeći dokazi, ograde i plan poštenog TRAIN mjerenja.
- [`dispatch` okruženje](DISPATCH_CONTROL_ENV.md) - TASK-054/ADR-069/070: ugovor `dispatch-line-v2` (74 vrijednosti, historija linija); izabrana platforma.
- [TASK-051 checklista za preregistraciju](TASK_051_PREREG_CHECKLIST.md) - šta plan mora fiksirati prije koda i ishoda, ista za `timed` i `dispatch`; ne donosi odluke.
- [Da li budžet djeluje](BUDGET_RESPONSE_CHECK.md) - TASK-053/ADR-067: preregistrovana provjera prije TASK-051; najbolji plan s više smjena, ocijenjen na drugom seedu.
- [Faza B: tri varijante kontrole linije](CA_PHASE_B_COMPARISON.md) - TASK-048/ADR-064–065: preregistrovano poređenje na 59 sintetičkih požara; izbor `timed`.
- [Paritet native CA i bridgea](CA_CONTROL_PARITY.md) - TASK-048 faza A/ADR-063: matrica razlika P-01–P-17, uslovi i opcije za fazu B; bez promjene ponašanja.

- [Šira action-value provjera](ACTION_VALUE_ROBUSTNESS.md) - TASK-049/ADR-062, tri CA širenja i svih 61 TRAIN LOO; pozitivan, nestabilan razvojni prosjek, kriteriji nisu prošli.

- [Završni B1 action-value pokušaj](ACTION_VALUE_PILOT.md) - TASK-047 plan prije ishoda.

- [Sažeta SimFire/CA integracija](CA_CORE_INTEGRATION.md) - Opseg manje grane i provjere.

- [Dataset: šta imamo i šta ćemo koristiti](DATASET.md) - Dataset Review
- [Experiment log](EXPERIMENT_LOG.md) - Experiment Log
- [FPA-FOD/FEDS crosswalk i benchmark gate](FPA_FEDS_CROSSWALK.md) - Data Quality Audit
- [Firehose/Cell2Fire izvršavanje — 2026-10-28](FIREHOSE_VERIFICATION.md) - Verification Record
- [Istraživački protokol — draft v1, 2026-10-28](PROTOCOL.md) - Research Protocol
- [SimFire/FEDS runner environment](SIMFIRE_ENVIRONMENT.md) - verified Python 3.9 setup, TRAIN-only no-op gate failure, and next diagnostic steps
- [Sintetičko CA trening okruženje](SYNTHETIC_CA_ENV.md) - Environment Specification, ADR-028 simulator, jedinice, nagrada i podjela podataka
- [Stvarni požari: izbor podataka i granica zaključaka](REAL_FIRE_DATASETS.md) - Dataset Review
- [Od stvarnog požara do Cell2Fire scenarija](REAL_CASE_PIPELINE.md) - Data Pipeline Design, X/Y format i ograničenja
- [Zahtjevi i kriteriji profesora](REQUIREMENTS_AND_RUBRIC.md) - Requirements
- [Simulator i pretrained feasibility audit](SIMULATOR_AUDIT.md) - Audit
- [Izvori i literatura](SOURCES.md) - Reference
