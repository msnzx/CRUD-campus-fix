# Batch 5 addendum A11 (2026-11-21): owner approves v3, with fallback B

This file is an addition to freeze batch5-v1. No hashed file was changed.

**Owner statement, quoted:** "approve v3 with fallback B"

**Approved by:** Akaki Jvarsheishvili (owner), 2026-11-21.

## What is approved

| File | sha256 | Use |
|---|---|---|
| `kaggle/batch5_train_v3.py` | `db457d87e8dbc092ca874f4f5ca81899d1aa273add1584932b1312888404aade` | The pilot, now (notebook version 4) |
| Runner v3 (`kaggle_runs/runner_v3_batch5_pilot.py`) | `06704e43fa24a4b9f94658dd1b1855958a1c905ce64c93da642fef42768452a2` | Embeds v3; same pinned versions, model commit and private notebook |
| `kaggle/batch5_train_v3b.py` (**fallback B**) | `6946f2d3b5c7f5b4216ee75de5bd30cd0ef59ed02be88b256b4e7b11a94cf08f` | Used **only if** the v3 pilot runs out of GPU memory, and run once |

**What fallback B changes.** `batch5_train_v3b.py` differs from v3 only in `PER_DEVICE_BATCH, GRAD_ACCUM = 1, 16` instead of `2, 8`. The effective batch stays 16, and v3b was built and hashed before any v3 result was known.

## Rules

- If the v3 pilot fails for any reason **other than** running out of GPU memory, the work **stops and is reported**. Fallback B is not used.
- If v3b is used, its runner is hashed in the next addendum before it is pushed.
- Whichever version passes the pilot is the version used for the grid.

**Unchanged:** every frozen setting. These runs are **the pilot only** (10 steps, weights discarded).
