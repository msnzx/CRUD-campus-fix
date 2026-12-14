# Batch 5 addendum A10 (2026-11-21): pilot attempt 3 ran out of GPU memory on step 1; proposed v3 (NOT yet approved or run)

This file is an addition to freeze batch5-v1. No hashed file was changed: v1 (`eaf76c5e…`) and v2 (`7aa3f3f0…`) are unchanged.

## 1. Attempt 3: v2 as approved in A9 (notebook version 3, private; anonymous page returns 404)

**The A8 fixes worked:**
- the pinned versions installed;
- Qwen3-8B `b968826d…` loaded;
- the compute dtype was **`torch.float16`**;
- there was no `warmup_ratio` error.

**Then it ran out of GPU memory** on the first of the 10 pilot steps (`0/10`), during the loss calculation:

> `torch.OutOfMemoryError: CUDA out of memory. Tried to allocate 1.05 GiB. GPU 0 has a total capacity of 14.56 GiB of which 1.00 GiB is free … 12.21 GiB is allocated by PyTorch`

**No training step completed, no weights were saved,** and no `PILOT_REPORT.json` exists.

**Archived** in `kaggle_runs/pilot_attempt3/`:

| File | sha256 |
|---|---|
| `campusfix-batch5-pilot.log` | `b2b8e977…` |
| `ENV_RECORD.json` | `e052de67…` |

**Probable cause, read in the peft 0.22.0 source** (`utils/other.py`):
- `prepare_model_for_kbit_training` casts **every non-4-bit fp16 parameter to fp32**.
- On Qwen3-8B that includes the input embedding and output (lm_head) matrices, each 151,936 × 4,096 ≈ 622M parameters.
- Holding both in fp32 instead of fp16 costs about **2.5 GB** extra (arithmetic, not measured).

## 2. Proposed v3 (awaiting owner approval; nothing pushed)

**`kaggle/batch5_train_v3.py`**, sha256 `db457d87e8dbc092ca874f4f5ca81899d1aa273add1584932b1312888404aade`. It is a new file and changes v2 in two ways.

1. **`prep_kbit()` replaces peft's `prepare_model_for_kbit_training`.** It does the same steps:
   - freezes the base weights;
   - puts the 1-D norm weights in fp32;
   - turns on activation checkpointing (`use_reentrant=False`);
   - turns on input gradients.

   But it **leaves the two 2-D embedding and output matrices in fp16**. These matrices are frozen and not trained, and the LoRA weights stay in fp32 (peft's default).
2. **`PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`**, the setting PyTorch's own error message suggests. It only changes how the allocator manages memory, not the computation.

**Runner v3** (`kaggle_runs/runner_v3_batch5_pilot.py`, `06704e43…`): identical to runner v2 except that it embeds v3 and checks its hash. Same pinned versions, same model commit, same private notebook. It still runs **the pilot only**.

**What has been checked.** The `activation_checkpointing_enable` and `enable_input_require_grads` calls exist in transformers 5.24.0. **It is not known yet whether v3 fits in memory;** the pilot will show it.

## 3. Owner decision: a fallback if v3 still runs out of memory

**Option A:** stop and report, with no further change.

**Option B (pre-approved fallback):** if the v3 pilot runs out of memory, rerun it once with **1 per device × 16 accumulation** instead of 2 × 8.
- The effective batch stays 16, and the frozen manifest records only the effective batch.
- transformers normalizes the loss over the tokens in the whole accumulated batch (`num_items_in_batch`), so the update is the same up to floating-point differences.
- This would be recorded in its own addendum, with its own hash, before it is pushed.
