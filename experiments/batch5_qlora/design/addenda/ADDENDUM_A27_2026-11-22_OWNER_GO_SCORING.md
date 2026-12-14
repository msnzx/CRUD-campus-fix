# Batch 5 addendum A27 (2026-11-22, 21:10 ET): the owner's go for primary scoring

This file is an addition to freeze batch5-v1. No hashed file was changed. It was written **before** any test-set call.

**Owner statement, quoted:** "go: score Batch 5"

**Recorded in:** `scoring/GO_OWNER.json`, sha256 `95123fe58dad0ee61a232d4d26c30bf4d4ab85bc5191b357a5f207062cfb13ec`.

## What the go covers

- **Primary scoring:** `batch5_score.py` (`2414f503…`, A18), unchanged.
- **Order:** `run --arm B0`, then `run --arm FT`, then `score`.
- **Models:** the pinned models (A25).
- **Payload:** Experiment 3's C0 payload with `think: false`, so " /no_think" is kept (A20 §3).

**Run rules:** the run window (blocked 09:00–16:15 ET), the 4 GB RAM gate and the memory guard all stay on. If the window closes or a gate stops a run, it resumes later from the append-only records.

## What it does not cover

The secondary no-suffix comparison (A20 §4) is **not** covered by this go.
