# Batch 5 addendum A7 (2026-11-21): pilot attempt 1 failed before any model was loaded

This file is an addition to freeze batch5-v1. No hashed file was changed.

## Before the run

**Dataset check.** The private dataset `kakijarsheishvili/campusfix` was downloaded with the Kaggle CLI (2.2.5). All three files match A5:

| File | sha256 starts |
|---|---|
| `train_chat.jsonl` | `5ac3090c…` |
| `validation_chat.jsonl` | `658b0b79…` |
| `DATA_MANIFEST.json` | `9100f710…` |

**The notebook.** `kakijarsheishvili/campusfix-batch5-pilot`, version 1, pushed as a script.
- **Settings:** private (server metadata says `is_private: true`; anonymous requests return 404 for the page and 403 for the API), GPU T4 x2, internet requested.
- **Script:** it embeds `batch5_train.py` and checks its hash on Kaggle (OK, `eaf76c5e…`). It runs the **pilot only**.

## What happened

- **The pip install failed.** The session could not resolve `pypi.org` ("Temporary failure in name resolution"), so it had **no internet access**, even though the metadata requested it. Kaggle status: ERROR.
- **Nothing else ran:**
  - no package was installed;
  - **no model was downloaded or loaded, and no training step ran**;
  - no `ENV_RECORD.json` or `PILOT_REPORT.json` exists.
- **The likely cause has not been verified:** Kaggle only grants internet to accounts with a verified phone number.

The run is not counted as a pilot. Nothing in the design changes. The pilot will be re-run with the same script, settings and data once internet access works.
