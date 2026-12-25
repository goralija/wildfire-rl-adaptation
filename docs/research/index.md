# Istraživanje i podaci

## Podgrupe

- [Pregled 2026-11-11: literatura i dijagnoza](review-2026-11-11/index.md) - Research Review, odgovori na pet pitanja nakon ADR-032 i plan

## Dokumenti

- [Završni izvještaj](FINAL_REPORT.md) – od prvog sintetičkog testa do provjere na podacima FEDS-a za 2024.
- [Dnevnik eksperimenata](EXPERIMENT_LOG.md) – planovi, uzorci i sačuvani rezultati po fazama.
- [TASK-051 plan](TASK_051_PLAN.md) - ADR-071/072 (zamrznuto 2026-12-08): ciljevi C1–C3, uzorak, učenik, statistika, timing pilot i računanje na `dispatch` platformi.
- [TASK-051 dijagnoza](TASK_051_DIAGNOSIS.md) - 2026-12-09: zašto PPO ne nadmašuje slučajni izbor (ekipe grade ~4 ćelije linije, ishod određuje neopaženi seed širenja).
- [TASK-051 tačka povratka v2](TASK_051_RESTORE_V2.md) - 2026-12-09: kako se vratiti na stanje u kojem agent dostiže `downwind` (tag `task051-v2-downwind-level`, checkpointi, komande).
- [TASK-051 analiza gubitaka](TASK_051_LOSS_ANALYSIS.md) - 2026-12-12, opisno: agent gubi na rijetkim požarima gdje `downwind` pogađa tačno; prvu jedinicu u 75% slučajeva šalje u drugi, najčešće susjedni sektor.
- [Historija istraživanja](TASK_051_HISTORY.md) – zadaci TASK-051, TASK-057, TASK-007 i TASK-052 do 17. decembra 2026.
- [Završni izvještaj, sintetički dio](FINAL_REPORT_SYNTHETIC.md) – budžet, hibrid na T2 i zaštita zone na T3.
- [Program završne faze](FINAL_PHASE_PLAN.md) - 2026-12-15: stvarni TRAIN, VALIDATION i TEST 2024 korak po korak, odluke D1–D7, raspored i rizici; PDF u `reports/figures/final-phase-plan.pdf`.
- [Pregled preostalog posla iz decembra](PROJECT_REMAINING_WORK.md) – historijski plan, dopunjen nakon TASK-007.
- [Plan poslije TASK-051](ROADMAP_AFTER_TASK051.md) – raniji redoslijed faza i uslovi prelaska iz ADR-078.
- [Izbor platforme](PLATFORM_CHOICE.md) - TASK-055/ADR-070: sva mjerenja `timed` naspram `dispatch` i razlog za `dispatch`.
- [CA naspram SimFire-a](CA_VS_SIMFIRE_EVIDENCE.md) - TASK-056: postojeći dokazi, ograde i plan poštenog TRAIN mjerenja.
- [`dispatch` okruženje](DISPATCH_CONTROL_ENV.md) – opis platforme i razlike između ulaza za v2 (74), v3 (82) i v3p (92).
- [TASK-051 checklista za preregistraciju](TASK_051_PREREG_CHECKLIST.md) - šta plan mora fiksirati prije koda i ishoda, ista za `timed` i `dispatch`; ne donosi odluke.
- [Da li budžet djeluje](BUDGET_RESPONSE_CHECK.md) - TASK-053/ADR-067: preregistrovana provjera prije TASK-051; najbolji plan s više smjena, ocijenjen na drugom seedu.
- [Faza B: tri varijante kontrole linije](CA_PHASE_B_COMPARISON.md) - TASK-048/ADR-064–065: preregistrovano poređenje na 59 sintetičkih požara; izbor `timed`.
- [Paritet native CA i bridgea](CA_CONTROL_PARITY.md) - TASK-048 faza A/ADR-063: matrica razlika P-01–P-17, uslovi i opcije za fazu B; bez promjene ponašanja.

- [Šira action-value provjera](ACTION_VALUE_ROBUSTNESS.md) - TASK-049/ADR-062, tri CA širenja i svih 61 TRAIN LOO; pozitivan, nestabilan razvojni prosjek, kriteriji nisu prošli.

- [Završni B1 action-value pokušaj](ACTION_VALUE_PILOT.md) - TASK-047 plan prije ishoda.

- [Sažeta SimFire/CA integracija](CA_CORE_INTEGRATION.md) - Opseg manje grane i provjere.

- [Dataset: šta imamo i šta ćemo koristiti](DATASET.md) - Dataset Review
- [FPA-FOD/FEDS crosswalk i benchmark gate](FPA_FEDS_CROSSWALK.md) - Data Quality Audit
- [Firehose/Cell2Fire izvršavanje — 2026-10-28](FIREHOSE_VERIFICATION.md) - Verification Record
- [Istraživački protokol — draft v1, 2026-10-28](PROTOCOL.md) - Research Protocol
- [SimFire/FEDS runner environment](SIMFIRE_ENVIRONMENT.md) - verified Python 3.9 setup, TRAIN-only no-op gate failure, and next diagnostic steps
- [Sintetičko CA trening okruženje](SYNTHETIC_CA_ENV.md) - ranija specifikacija iz ADR-028. Rezultati su poništeni odlukom ADR-029.
- [Stvarni požari: izbor podataka i granica zaključaka](REAL_FIRE_DATASETS.md) - Dataset Review
- [Od stvarnog požara do Cell2Fire scenarija](REAL_CASE_PIPELINE.md) - Data Pipeline Design, X/Y format i ograničenja
- [Zahtjevi i kriteriji profesora](REQUIREMENTS_AND_RUBRIC.md) - Requirements
- [Simulator i pretrained feasibility audit](SIMULATOR_AUDIT.md) - Audit
- [Izvori i literatura](SOURCES.md) - Reference
