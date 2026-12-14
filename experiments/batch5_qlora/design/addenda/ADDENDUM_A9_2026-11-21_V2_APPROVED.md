# Batch 5 addendum A9 (2026-11-21): owner approves the v2 code

This file is an addition to freeze batch5-v1. No hashed file was changed.

**Owner statement, quoted:** "approve v2"

**Approved by:** Akaki Jvarsheishvili (owner), 2026-11-21.

**What is approved:** the changes proposed in addendum A8, section 2.

| File | sha256 | Change |
|---|---|---|
| `kaggle/batch5_train_v2.py` | `7aa3f3f0979e2676fbbdebdb7b94e3c76681d0d27e64e7437f6d49f7f10d71d8` | `warmup_steps=0.03`, the same rule as the old `warmup_ratio`; fp16 on GPUs without native bf16 |
| Runner v2 (`kaggle_runs/runner_v2_batch5_pilot.py`) | `d5463d30becf0d5eba82a338552e82293aa0f8a1ce032784c5fe106f5517e69b` | Pins the package versions listed in A8; uses Qwen3-8B commit `b968826d9c46dd6066d109eabc6255188de91218` |

**From now on,** `batch5_train_v2.py` replaces `batch5_train.py` for the pilot and the grid. v1 is kept unchanged.

**Unchanged:** every frozen setting. The run is still **the pilot only** (10 steps, weights discarded), in the same private notebook `kakijarsheishvili/campusfix-batch5-pilot`, which becomes version 3.
