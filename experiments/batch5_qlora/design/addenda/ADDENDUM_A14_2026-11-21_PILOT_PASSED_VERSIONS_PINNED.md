# Batch 5 addendum A14 (2026-11-21): pilot passed (attempt 5, v4); versions pinned (item f); grid runner prepared (NOT yet approved or run)

This file is an addition to freeze batch5-v1. No hashed file was changed.

## 1. Pilot attempt 5: v4 as approved in A13 (notebook version 5, private; anonymous page returns 404). Status: COMPLETE

| Check | Result |
|---|---|
| Effective batch | **16.** Epoch +0.0625 per update (16 updates per epoch); 0.468 samples/s × 341.6 s ≈ 160 tickets in 10 updates. `n_gpu = 1`, and the v4 guard passed. |
| Loss mask | `mask_ok: true`. Supervised text is `{"issue_type":"Elevator","priority":"URGENT"}<|im_end|>` only. |
| Thinking | Disabled: the prompt ends with an empty `<think>` block |
| Length | Longest example 466 tokens, so all fit 1024 |
| Compute dtype | `torch.float16` |
| Peak GPU memory | 8.74 GB |
| Training loss over the 10 updates | 0.529 → 0.053 |
| Time per update (measured) | **34.2 s** |

**One fp16 overflow.** At update 5 the gradient norm was `nan` and the learning rate held at 1.5e-4 for one step. This is the fp16 loss scaler skipping an overflowing step and lowering its scale, which is expected with fp16 mixed precision. It is recorded here because the grid runs will use the same mechanism.

**The pilot's weights were discarded.**

**Archived** in `kaggle_runs/pilot_attempt5/`:

| File | sha256 |
|---|---|
| `ENV_RECORD.json` | `a1837b8206a523ffaad93a3955874908d6d73952b6670afa2cab0e32a3d8eb3f` |
| `PILOT_REPORT.json` | `6148bf44…` |
| `campusfix-batch5-pilot.log` | `ad6cdb65…` |

## 2. Pinned environment (item f), taken from `ENV_RECORD.json` above

| Item | Value |
|---|---|
| Kaggle image | `gcr.io/kaggle-gpu-images/python@sha256:fc720c15545eb096a510e1f085b17fc118387a007599424d953a4f327b71cacf` |
| Python / CUDA | 3.13.16 / 13.0 |
| GPU | 1 × Tesla T4 used (2 present), driver 580.178.04 |
| torch | 2.11.0+cu130 |
| transformers | 5.24.0 |
| peft | 0.22.0 |
| bitsandbytes | 0.50.2 |
| accelerate | 1.16.0 |
| datasets | 5.2.0 |
| huggingface_hub | 2.4.0 |
| safetensors | 0.8.0 |
| tokenizers | 0.23.3 |
| numpy / scipy | 2.1.3 / 1.16.3 |
| Full `pip freeze` sha256 | `64e2a457f87f…` |
| Base model | `Qwen/Qwen3-8B` at commit **`b968826d9c46dd6066d109eabc6255188de91218`** |
| Compute dtype | fp16 |

**Not pinned:** llama.cpp and the Ollama version for scoring. They are pinned in the export and scoring addendum, before scoring.

## 3. GPU-time estimate for the grid

- **Training:** 34.2 s per update × 16 updates per epoch × (2 + 3 + 2 + 3) = 10 epochs = 5,472 s ≈ **1.5 h**. This is arithmetic on the measured pilot rate.
- **Not measured:** loading the model 4 times and generating validation predictions (4 × 45 greedy generations). As a guess, they add perhaps 0.5–1 h, for a total of roughly **2–2.5 h on one T4**.

## 4. Grid runner (prepared, awaiting owner approval; nothing pushed)

- **File:** `kaggle_runs/runner_grid_v4.py`, sha256 `eee4aa02833b810c31299399c233914057097da18d6818f80da4b2c06f383921`.
- **Notebook:** a **new private notebook**, `kakijarsheishvili/campusfix-batch5-grid`, on GPU T4 x2 (one GPU used), with internet on and the same dataset.
- **What it does:**
  - embeds v4 (`43a348f8…`) and this pilot's `ENV_RECORD.json` (`a1837b82…`), checking both hashes;
  - prints the Kaggle image;
  - installs the pinned versions;
  - runs `grid --revision b968826d…`.
- **Guards built into v4:**
  - it refuses to train if any installed version differs from the pilot record, or if the model revision differs;
  - it refuses to train unless the effective batch is exactly 16.
- **What the grid does:** trains the 4 frozen configurations (lr 1e-4 or 2e-4 × 2 or 3 epochs, seed 20261121), scores each on the 45 validation tickets, and applies the frozen selection rule.
- **Outputs:** `SELECTION.json`, 4 adapters and the validation predictions.
- **The test set is not on Kaggle.**
