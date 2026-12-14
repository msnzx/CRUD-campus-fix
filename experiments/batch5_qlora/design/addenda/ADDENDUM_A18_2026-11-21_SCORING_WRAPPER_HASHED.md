# Batch 5 addendum A18 (2026-11-21, overnight): scoring wrapper hashed before use

This file is an addition to freeze batch5-v1. No hashed file was changed. It was written **before** the wrapper ran on anything, including fake data.

| File | sha256 |
|---|---|
| `.campusfix-private/batch5_qlora_20261121/scoring/batch5_score.py` | `2414f5039ffb929850d0b5b39b41d7f8a68ff57e8106f9ac5dd26914015cdafe` |

## What is reused from Experiment 3, read-only

The wrapper imports Experiment 3's frozen `exp3.py` and uses:
- `make_caller("C0", …)`: the C0 prompt `bd9ec1c9…` with production parsing through `backend/app/classify.py`;
- `per_case`, `arm_metrics`, `mcnemar_exact` and `boot_ci`;
- `run_window_ok`: runs are blocked 09:00–16:15 ET every day, and no chunk starts within 15 minutes of 09:00;
- `load_eval`, `ref_data`, `prompt_hashes`;
- bench's memory guard, `to_prediction` and `unload_all`.

**`exp3.log()` is never called,** so nothing is written into Experiment 3's folder. Logs go to `scoring/run_batch5.log`.

## Gates before any test-set call (`run`)

The wrapper refuses to start unless all of these hold:
1. The Batch 5 freeze verifies.
2. The Experiment 3 test-set hashes verify: cases, `labels_final`, `APPROVAL.json` and Experiment 3's freeze manifest.
3. The C0 prompt hash matches.
4. **`scoring/GO_OWNER.json` exists.** It is written only on the owner's go.
5. The run window is open.
6. Ollama is 0.40.8, and the model digest equals the value pinned in `ollama/OLLAMA_MODELS.json`.
7. At least 4 GB of RAM is free.

The raw records are append-only and the run can resume.

## Preregistered rule, implemented for FT against B0

| ID | Rule |
|---|---|
| H1 | Priority accuracy on all 120 cases is higher, and the exact two-sided McNemar p < 0.05 (no Holm) |
| S1 | Urgent found: FT ≥ B0 (zero fewer) |
| S2 | False alerts rise by at most 3 |
| S3 | Plain-case accuracy drops by at most 5 points |
| S4 | Failures: FT ≤ B0 |
| S5 | Mean latency ≤ 1.2 × B0 |

- **S3 is checked in integer form,** `100 × (F − B) ≥ −5 × n_plain`. On 60 plain cases that allows exactly 3 more wrong, which avoids floating-point rounding at the boundary. Experiment 3's float form gives the same result except at that exact boundary.
- **Descriptive only:** wording errors, pair consistency, urgent cases predicted LOW (listed), and bootstrap 95% CIs (10,000 resamples, seed 20261121).

**`selftest` uses fabricated rows and one fabricated case.** It reads no test case and calls no Ollama.
