# Batch 5 addendum A15 (2026-11-21): owner approves the grid

This file is an addition to freeze batch5-v1. No hashed file was changed.

**Owner statement, quoted:** "approve grid"

**Approved by:** Akaki Jvarsheishvili (owner), 2026-11-21.

**What is approved:** running the grid prepared in addendum A14, section 4.

| Item | Value |
|---|---|
| Grid runner | `kaggle_runs/runner_grid_v4.py`, sha256 `eee4aa02833b810c31299399c233914057097da18d6818f80da4b2c06f383921` |
| Training code | v4, `43a348f8…` |
| Pinned environment | Pilot `ENV_RECORD.json`, `a1837b82…` |
| Model | Qwen3-8B, commit `b968826d…` |
| Notebook | New private notebook `kakijarsheishvili/campusfix-batch5-grid`, GPU T4 x2 (one GPU used), internet on, dataset `kakijarsheishvili/campusfix` |

**What the grid does:** trains the 4 frozen configurations (lr 1e-4 or 2e-4 × 2 or 3 epochs, seed 20261121, effective batch 16), scores each on the 45 validation tickets, and applies the frozen selection rule.

**Unchanged:** every frozen setting. The test set is not used. Scoring on the 120 test cases waits for the export and scoring code, which is hashed in its own addendum.
