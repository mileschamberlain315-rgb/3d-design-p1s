# Intellisaurus Ralph Critic Loop — Machine-Verified Scorecard

- **Timestamp (UTC):** `2027-01-01T19:33:21Z`
- **Rubric Gate:** `critic_ralph/INTELLISAURUS_20_DOS_AND_20_DONTS.md` (`ID-DO-01..20`, `ID-DN-01..20` & SPEC v008 `ID-OMNI-01..06`)
- **Overall Verdict:** **PASS** (`12/12` variants passed, `0` critical fails, elapsed `28.50s`)

## Executive Summary (All Audited Variants)

| Variant Slug | Species | Do's (20) | Don'ts (20) | Omni (6) | ArchZ | HalluxZ | SickleZ | Plates WT (.stl/.3mf) | Max Ext | Max OH45 | Collisions | Walk/Run | Status | Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `allosaurus_varA_jurassic_tendon` | `allosaurus` | 20/20 | 20/20 | 6/6 | 4.91 mm | 7.87 mm | — | 9/9 & 9/9 | 200.0 mm | 10.43% | 0.0000 | 20/20 & 20/20 | `UNTESTED` | **PASS** |
| `allosaurus_varB_intellisaurus_hatchet` | `allosaurus` | 20/20 | 20/20 | 6/6 | 4.93 mm | 7.77 mm | — | 9/9 & 9/9 | 200.0 mm | 10.69% | 0.0000 | 20/20 & 20/20 | `UNTESTED` | **PASS** |
| `allosaurus_varC_crested_biomech` | `allosaurus` | 20/20 | 20/20 | 6/6 | 5.22 mm | 7.52 mm | — | 9/9 & 9/9 | 200.0 mm | 10.16% | 0.0000 | 20/20 & 20/20 | `UNTESTED` | **PASS** |
| `baby_varA_cute_tendon` | `trex_baby` | 20/20 | 20/20 | 6/6 | 5.09 mm | 8.10 mm | — | 9/9 & 9/9 | 200.0 mm | 10.00% | 0.0000 | 20/20 & 20/20 | `UNTESTED` | **PASS** |
| `baby_varB_intellisaurus_playful` | `trex_baby` | 20/20 | 20/20 | 6/6 | 5.18 mm | 7.99 mm | — | 9/9 & 9/9 | 200.0 mm | 10.33% | 0.0000 | 20/20 & 20/20 | `UNTESTED` | **PASS** |
| `baby_varC_chubby_biomech` | `trex_baby` | 20/20 | 20/20 | 6/6 | 5.27 mm | 7.73 mm | — | 9/9 & 9/9 | 200.0 mm | 10.05% | 0.0000 | 20/20 & 20/20 | `UNTESTED` | **PASS** |
| `trex_varA_tendon_apex` | `trex_adult` | 20/20 | 20/20 | 6/6 | 6.59 mm | 11.24 mm | — | 15/15 & 15/15 | 232.5 mm | 10.20% | 0.0000 | 20/20 & 20/20 | `UNTESTED` | **PASS** |
| `trex_varB_intellisaurus_gimbal` | `trex_adult` | 20/20 | 20/20 | 6/6 | 7.04 mm | 11.10 mm | — | 15/15 & 15/15 | 232.5 mm | 10.58% | 0.0000 | 20/20 & 20/20 | `UNTESTED` | **PASS** |
| `trex_varC_biomech_muscular` | `trex_adult` | 20/20 | 20/20 | 6/6 | 7.24 mm | 10.74 mm | — | 15/15 & 15/15 | 232.5 mm | 10.11% | 0.0000 | 20/20 & 20/20 | `UNTESTED` | **PASS** |
| `utahraptor_varA_stalker_tendon` | `utahraptor` | 20/20 | 20/20 | 6/6 | 4.91 mm | 7.87 mm | 12.24 | 9/9 & 9/9 | 200.0 mm | 10.31% | 0.0000 | 20/20 & 20/20 | `UNTESTED` | **PASS** |
| `utahraptor_varB_intellisaurus_sprint` | `utahraptor` | 20/20 | 20/20 | 6/6 | 5.00 mm | 7.77 mm | 12.19 | 9/9 & 9/9 | 200.0 mm | 10.40% | 0.0000 | 20/20 & 20/20 | `UNTESTED` | **PASS** |
| `utahraptor_varC_sickle_biomech` | `utahraptor` | 20/20 | 20/20 | 6/6 | 5.29 mm | 7.52 mm | 13.64 | 9/9 & 9/9 | 200.0 mm | 10.09% | 0.0000 | 20/20 & 20/20 | `UNTESTED` | **PASS** |

## Cross-Variant Telemetry Distinctness (Per Species)

- **`allosaurus`**: PASS (`3/3` distinct live kinematics signatures)
- **`trex_adult`**: PASS (`3/3` distinct live kinematics signatures)
- **`trex_baby`**: PASS (`3/3` distinct live kinematics signatures)
- **`utahraptor`**: PASS (`3/3` distinct live kinematics signatures)

## Per-Variant 46-Gate Audit Details (40 Intellisaurus + 6 SPEC v008 Omni)

### `allosaurus_varA_jurassic_tendon` — PASS (20/20 Do's, 20/20 Don'ts, 6/6 Omni)
- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`).
- **Live Phase Telemetry:** keys=`22`, walk `tail_yaw=-13.93°`, `neck_yaw=12.94°`, `jaw=26.00°`, `closure_err=0.000000 mm`.

### `allosaurus_varB_intellisaurus_hatchet` — PASS (20/20 Do's, 20/20 Don'ts, 6/6 Omni)
- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`).
- **Live Phase Telemetry:** keys=`22`, walk `tail_yaw=-15.32°`, `neck_yaw=16.17°`, `jaw=32.00°`, `closure_err=0.000000 mm`.

### `allosaurus_varC_crested_biomech` — PASS (20/20 Do's, 20/20 Don'ts, 6/6 Omni)
- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`).
- **Live Phase Telemetry:** keys=`22`, walk `tail_yaw=-18.39°`, `neck_yaw=14.88°`, `jaw=42.00°`, `closure_err=0.000000 mm`.

### `baby_varA_cute_tendon` — PASS (20/20 Do's, 20/20 Don'ts, 6/6 Omni)
- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`).
- **Live Phase Telemetry:** keys=`22`, walk `tail_yaw=-12.94°`, `neck_yaw=13.93°`, `jaw=17.00°`, `closure_err=0.000000 mm`.

### `baby_varB_intellisaurus_playful` — PASS (20/20 Do's, 20/20 Don'ts, 6/6 Omni)
- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`).
- **Live Phase Telemetry:** keys=`22`, walk `tail_yaw=-14.23°`, `neck_yaw=17.41°`, `jaw=23.53°`, `closure_err=0.000000 mm`.

### `baby_varC_chubby_biomech` — PASS (20/20 Do's, 20/20 Don'ts, 6/6 Omni)
- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`).
- **Live Phase Telemetry:** keys=`22`, walk `tail_yaw=-17.07°`, `neck_yaw=16.02°`, `jaw=23.00°`, `closure_err=0.000000 mm`.

### `trex_varA_tendon_apex` — PASS (20/20 Do's, 20/20 Don'ts, 6/6 Omni)
- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`).
- **Live Phase Telemetry:** keys=`22`, walk `tail_yaw=-12.41°`, `neck_yaw=12.41°`, `jaw=16.99°`, `closure_err=0.000000 mm`.

### `trex_varB_intellisaurus_gimbal` — PASS (20/20 Do's, 20/20 Don'ts, 6/6 Omni)
- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`).
- **Live Phase Telemetry:** keys=`22`, walk `tail_yaw=-13.65°`, `neck_yaw=15.51°`, `jaw=19.59°`, `closure_err=0.000000 mm`.

### `trex_varC_biomech_muscular` — PASS (20/20 Do's, 20/20 Don'ts, 6/6 Omni)
- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`).
- **Live Phase Telemetry:** keys=`22`, walk `tail_yaw=-15.14°`, `neck_yaw=14.27°`, `jaw=24.29°`, `closure_err=0.000000 mm`.

### `utahraptor_varA_stalker_tendon` — PASS (20/20 Do's, 20/20 Don'ts, 6/6 Omni)
- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`).
- **Live Phase Telemetry:** keys=`22`, walk `tail_yaw=-12.44°`, `neck_yaw=12.94°`, `jaw=22.00°`, `closure_err=0.000000 mm`.

### `utahraptor_varB_intellisaurus_sprint` — PASS (20/20 Do's, 20/20 Don'ts, 6/6 Omni)
- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`).
- **Live Phase Telemetry:** keys=`22`, walk `tail_yaw=-13.68°`, `neck_yaw=16.17°`, `jaw=28.00°`, `closure_err=0.000000 mm`.

### `utahraptor_varC_sickle_biomech` — PASS (20/20 Do's, 20/20 Don'ts, 6/6 Omni)
- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`).
- **Live Phase Telemetry:** keys=`22`, walk `tail_yaw=-16.42°`, `neck_yaw=14.88°`, `jaw=36.00°`, `closure_err=0.000000 mm`.

