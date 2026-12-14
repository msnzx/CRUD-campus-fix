# Batch 5 addendum A13 (2026-11-21): owner approves v4

This file is an addition to freeze batch5-v1. No hashed file was changed.

**Owner statement, quoted:** "approve V4"

**Approved by:** Akaki Jvarsheishvili (owner), 2026-11-21.

**What is approved:** the changes proposed in addendum A12, section 2.

| File | sha256 |
|---|---|
| `kaggle/batch5_train_v4.py` | `43a348f83f529afa7f868263a992e1e456f46e09e63ece0b123e40c99827bbc8` |
| Runner v4 (`kaggle_runs/runner_v4_batch5_pilot.py`) | `dee932173ee3605811e6c3a51fa1023b279e5f046f0bb2781d9749dca17af821` |

**What v4 changes:**
- the script sees one GPU (`CUDA_VISIBLE_DEVICES=0`);
- a guard requires an effective batch of exactly 16 and `n_gpu == 1`.

**From now on,** v4 is the training code for the pilot and the grid. Earlier versions are kept unchanged. Fallback B (v3b) is superseded and will not be used: attempt 4 showed no memory problem, and a v4-based fallback would need its own approval.

**Unchanged:** every frozen setting. The run is **the pilot only**, as notebook version 5 of the same private notebook.
