# Batch 5 addendum A12 (2026-11-21): pilot attempt 4 completed but used an effective batch of 32; proposed v4 (NOT yet approved or run)

This file is an addition to freeze batch5-v1. No hashed file was changed: v1, v2, v3 and v3b are unchanged.

## 1. Attempt 4: v3 as approved in A11 (notebook version 4, private; anonymous page returns 404)

**Status: COMPLETE.** There was no out-of-memory error, so **fallback B (v3b) was not used**.

**The pilot's own checks passed:**

| Check | Result |
|---|---|
| Loss mask | `mask_ok: true`. The supervised text is exactly `{"issue_type":"Elevator","priority":"URGENT"}<|im_end|>` |
| Prompt | Ends with Qwen3's empty `<think>\n\n</think>` block (thinking disabled) |
| Length | Longest example 466 tokens, so all fit 1024 |
| Compute dtype | `torch.float16` |
| Peak GPU memory | 10.99 GB |
| Training loss over the 10 steps | 0.954 → 0.072 |

**The environment matches attempt 3 exactly** (`ENV_RECORD.json` sha256 `e052de67…`):

| Item | Value |
|---|---|
| Python | 3.13.16 |
| torch | 2.11.0+cu130 |
| transformers | 5.24.0 |
| peft | 0.22.0 |
| bitsandbytes | 0.50.2 |
| accelerate | 1.16.0 |
| datasets | 5.2.0 |
| huggingface_hub | 2.4.0 |
| safetensors | 0.8.0 |
| tokenizers | 0.23.3 |
| Model revision | `b968826d9c46dd6066d109eabc6255188de91218` |
| GPU | 2 × Tesla T4 |

**Defect found: the effective batch was 32, not the frozen 16.**
- The log shows the epoch advancing 0.125 per step (8 steps per epoch) and 0.534 samples/s × 599 s ≈ 320 tickets over 10 steps.
- **Cause**, in the transformers 5.24.0 source: `train_batch_size = per_device_train_batch_size × n_gpu`. Kaggle exposes 2 GPUs, so the effective batch was 2 × 2 × 8 = 32. The model itself sat on GPU 0 only.
- The pilot's weights were discarded and are used for nothing.
- **Its timing does not carry over:** 59.94 s per update was measured at 32 tickets per update, and the report's "2.66 h" estimate wrongly assumed 16 steps per epoch.

**Archived** in `kaggle_runs/pilot_attempt4/`:

| File | sha256 |
|---|---|
| `campusfix-batch5-pilot.log` | `244ebf29…` |
| `ENV_RECORD.json` | `e052de67…` |
| `PILOT_REPORT.json` | `bf1212ae…` |

## 2. Proposed v4 (awaiting owner approval; nothing pushed)

**`kaggle/batch5_train_v4.py`**, sha256 `43a348f83f529afa7f868263a992e1e456f46e09e63ece0b123e40c99827bbc8`. It is a new file and changes v3 in two ways.

1. **`CUDA_VISIBLE_DEVICES=0` is set before torch loads,** so the Trainer sees one GPU (`n_gpu = 1`).
2. **A guard in `make_trainer()`** refuses to train unless `n_gpu == 1` and `train_batch_size × gradient_accumulation_steps == 16`.

**Runner v4** (`kaggle_runs/runner_v4_batch5_pilot.py`, `dee93217…`): identical to runner v3 except that it embeds v4. Same pinned versions, same model commit, same private notebook, **pilot only**.

**Why the pilot must run again:** a correct GPU-time estimate needs updates of 16 tickets, and the guard itself has to be checked. After that, the pinning addendum is written from v4's pilot.
