# Batch 5 addendum A16 (2026-11-21): grid attempt 1 failed in validation scoring after run 1; proposed v5 (NOT yet approved or run)

This file is an addition to freeze batch5-v1. No hashed file was changed: v1–v4 and the grid runner `eee4aa02…` are unchanged.

## 1. Grid attempt 1: approved in A15 (private notebook `campusfix-batch5-grid`, version 1; anonymous page returns 404)

**Startup checks passed:**
- v4 `43a348f8…` and the pilot `ENV_RECORD` `a1837b82…` hashes;
- the Kaggle image `fc720c15…` is the same as the pilot's;
- the pinned versions installed and the version guard passed.

**Run 1 (lr 1e-4, 2 epochs) trained correctly:**

| Check | Result |
|---|---|
| Updates | 32 (epoch +0.0625 per update, so an effective batch of 16) |
| Overflow steps | none |
| Training loss | 0.529 → 0.022 (mean 0.090) |
| Training time | 1,054 s |
| Adapter saved | sha256 `ccb5ec94d5c8899ab5e07c35da29e3d3f5470c47ffd247db3f8c5f6f0e66bc7a` |

**Then it crashed in `score_val`,** during the first validation generation:

> `RuntimeError: expected scalar type Float but found Half` (at `lm_head`)

- **Cause:** the norm weights are kept in fp32 (as peft does), so the hidden states reaching `lm_head` are fp32 while `lm_head` is fp16. Training runs under the Trainer's fp16 autocast, which reconciles the two; `score_val` generated without autocast.
- **Not reached:** no validation result, runs 2–4 and `SELECTION.json`.
- **The run-1 adapter is not used.** Kaggle starts every session from scratch, so the rerun trains run 1 again with the same seed. Only its hash is kept, in `kaggle_runs/grid_attempt1/`.

**Archived** in `kaggle_runs/grid_attempt1/`:

| File | sha256 |
|---|---|
| `campusfix-batch5-grid.log` | `3fae9927…` |
| `adapter_config.json` | `19f504be…` |

## 2. Proposed v5 (awaiting owner approval; nothing pushed)

**`kaggle/batch5_train_v5.py`**, sha256 `fb529ab0556ef248e6415e956691c13830e84a463b6b6c9837170b99a16a5e79`. It is a new file. The only code change from v4 is one line in `score_val`: generation runs inside `torch.autocast(device_type="cuda", dtype=fp16)`, the same autocast the Trainer uses in training. **The training code is unchanged.**

**Not tested locally:** no GPU run was made here. The grid will show whether it works.

**Grid runner v5** (`kaggle_runs/runner_grid_v5.py`, sha256 `c9248ccfa94ea5a428461abd6fa68ffac8db96ea33c1f1d0c83aa3e538cc7cd4`):
- identical to grid runner v4 except that it embeds v5;
- same pinned environment record, model commit and private notebook (version 2);
- all 4 configurations rerun from the start.

**Time estimate:** run 1 took 1,054 s of training. The whole attempt, from push to error, took about 25 minutes. The full grid is roughly **2–2.5 h**, which is a guess.
