# Batch 5 addendum A8 (2026-11-21): pilot attempt 2 failed before training; proposed v2 code (NOT yet approved or run)

This file is an addition to freeze batch5-v1. No hashed file was changed: `kaggle/batch5_train.py` (`eaf76c5e…`) is unchanged.

## 1. Attempt 2: same private notebook, unchanged (version 2, after the owner verified their phone)

**What worked:**
- Internet was available.
- The packages installed, and Kaggle chose the latest versions.
- `ENV_RECORD.json` was written.
- Qwen3-8B (revision `main`, which resolved to commit `b968826d9c46dd6066d109eabc6255188de91218`) was downloaded and **loaded in 4-bit**.

**Where it failed.** It crashed while building `TrainingArguments`, **before any training step**:

> `TypeError: TrainingArguments.__init__() got an unexpected keyword argument 'warmup_ratio'`

transformers 5.24.0 removed that argument. No `PILOT_REPORT.json` exists.

**Environment recorded:**

| Item | Value |
|---|---|
| Python | 3.13.16 |
| torch | 2.11.0+cu130 (CUDA 13.0) |
| transformers | 5.24.0 |
| peft | 0.22.0 |
| bitsandbytes | 0.50.2 |
| accelerate | 1.16.0 |
| datasets | 5.2.0 |
| huggingface_hub | 2.4.0 |
| GPU | 2 × Tesla T4, 15360 MiB, driver 580.178.04 |

**Second defect found:** the record shows compute dtype **`torch.bfloat16`**. The T4 has no native bf16; torch reports it as "supported" because it emulates it. The design says fp16 when the GPU lacks bf16, so the v1 code would have used the wrong dtype.

**Archived** in `.campusfix-private/batch5_qlora_20261121/kaggle_runs/`:

| File | sha256 |
|---|---|
| `pilot_attempt1/campusfix-batch5-pilot.log` | `6477b9f8…` |
| `pilot_attempt2/campusfix-batch5-pilot.log` | `5df2981d…` |
| `pilot_attempt2/ENV_RECORD.json` | `31761597…` |
| `runner_v1_batch5_pilot.py` | `5f813593…` |

## 2. Proposed fix (awaiting owner approval; nothing pushed)

**`kaggle/batch5_train_v2.py`**, sha256 `7aa3f3f0979e2676fbbdebdb7b94e3c76681d0d27e64e7437f6d49f7f10d71d8`. This is a new file; v1 is kept. It differs from v1 in exactly two lines plus a docstring note:

1. **Warmup argument.** `warmup_ratio=0.03` becomes `warmup_steps=0.03`. In transformers 5.24.0, a float in [0, 1) is a ratio of total steps, rounded up with `math.ceil` (`TrainingArguments.get_warmup_steps`). That is identical to the old rule, so the frozen 3% warmup is unchanged.
2. **Compute dtype.** bf16 only if the GPU's compute capability is 8.0 or higher; otherwise fp16. On the T4 that means **fp16**, as the design states.

**How it was checked:** against the transformers 5.24.0 and peft 0.22.0 source code. Every `TrainingArguments` keyword is present in 5.24.0, and the `apply_chat_template` and `get_peft_model` / `prepare_model_for_kbit_training` calls are compatible. **Not run on a GPU.**

**Runner v2** (`kaggle_runs/runner_v2_batch5_pilot.py`, `d5463d30…`): the same private notebook settings, plus two changes.
- It **pins** the exact versions above instead of installing the latest, which fixes item (f) on the versions seen in attempt 2.
- It passes the resolved model commit `b968826d…` instead of `main`.

**What it still runs:** the pilot only (10 steps, weights discarded). No frozen setting changes.
