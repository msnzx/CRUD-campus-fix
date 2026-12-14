# Batch 5 addendum A4 (2026-11-21): D8 review result, and training code hashed before use

This file is an addition to freeze batch5-v1. No hashed file was changed: the freeze, A1–A3, the raw files, `D8_SAMPLE_60.csv` and all `out/` files are unchanged. No ticket text or label was edited.

## 1. D8 label review: ACCEPTED

- **Result:** the owner marked **60 of 60 OK and 0 WRONG**. Under the frozen stop rule (accept only if 0 are wrong), **all 300 proposed labels are accepted**.
- **Notes recorded on seven rows:**

  | Rows | Owner note |
  |---|---|
  | G-117, G-179, G-261, G-052, G-218 | "borderline priority, accepted" |
  | G-137, G-064 | "issue type doubtful, priority accepted" |

- **How the review was done:** it was **assisted by Claude Sonnet 5.5**, which read all 60 rows against the r3 rubric. The owner, Akaki Jvarsheishvili, read the flagged rows and made the final decisions. **The owner did not read all 60 rows personally.**
- **Lockout exception:** 3 of the 8 tickets that use it (G-003, G-125, G-153) are in the sample and were marked OK. The other 5 (G-038, G-046, G-203, G-249, G-253) were covered only by the sample rule.

**Files.** The original sheet is kept unchanged; the filled copy is new.

| File | sha256 |
|---|---|
| `out/review/D8_SAMPLE_60.csv` (unchanged) | `07603cc7a0d056cd5e633edff28b110cbb6395909149877116c2cc36e9f982ae` |
| `out/review/filled/D8_SAMPLE_60_FILLED.csv` (new; adds a `review_process` column) | `3d1f85ef29db1bc83d985c80cdf3a3f1bbbbcf5af665ddd7337e881a44f7637d` |
| `out/review/D8_RESULT.json` | `65f7f2c980851fb3416a45eb6f3d4204551ad00962c7271e892bf050ef25e60d` |

## 2. Training code, hashed before it touches the data

| File | sha256 | Role |
|---|---|---|
| `kaggle/build_kaggle_data.py` | `004ede6adbf78b2b6bc813615bdbe3669ca2ae9a7042d938d0396ad44009fee7` | Runs locally, no model. Builds the chat-format dataset. |
| `kaggle/batch5_train.py` | `eaf76c5e98f2fcba01ac32495ee1045fec1a25a787cf272b4309f9aa8fc62566` | Runs on Kaggle: the pilot, then the 4-run grid |

**Checks so far:** both scripts parse (syntax check only). Neither has been run on a GPU.

**What `build_kaggle_data.py` does:**
- It refuses to run unless `train.jsonl` and `validation.jsonl` match A2 and D8 is ACCEPTED.
- **System prompt:** Experiment 3's C0 prompt, rebuilt with the frozen `prompts3.c0_system` and checked against `bd9ec1c9…`.
- **User message:** the ticket text, unchanged.
- **Assistant target:** `{"issue_type":"…","priority":"…"}`, the format C0 asks for and the scorer parses.
- The test set is never read.

**What `batch5_train.py` implements**, the frozen settings:
- QLoRA with NF4 and double quantization;
- LoRA rank 16, alpha 32, dropout 0.05, no bias, on all 7 attention and MLP projections;
- paged AdamW 8-bit, cosine schedule, warmup 0.03, max gradient norm 1.0, effective batch 2 × 8 = 16;
- max length 1024, where any longer example **stops the run** rather than being truncated;
- loss on the assistant tokens plus `<|im_end|>` only;
- Qwen3 chat template with thinking disabled;
- seed 20261121;
- grid lr {1e-4, 2e-4} × epochs {2, 3}, with the frozen selection rule on the 45 validation tickets (greedy decoding, production JSON parsing).

**Guards built into the training script:**
- The pilot runs **10 steps**, and its weights are discarded.
- The grid refuses to run unless:
  - the installed library versions equal the pilot record; and
  - `--revision` is the exact Hugging Face commit the pilot resolved.

## 3. Declared deviation

**The training loop uses `transformers.Trainer` with an explicit loss mask, not TRL's `SFTTrainer`.**
- The frozen toolkit list names TRL, but no frozen setting depends on it.
- `SFTTrainer`'s arguments for completion-only loss and chat templates have changed between versions. An explicit mask is checked directly in the pilot (`mask_ok`).
- Every frozen hyperparameter is unchanged.

## 4. Still to come, each in its own addendum

- **Pinning addendum:** the pilot's `ENV_RECORD.json` and `PILOT_REPORT.json` (library versions, Kaggle image and GPU, compute dtype, resolved model revision, measured GPU time). Written before the grid runs.
- **Before scoring:** the merge, GGUF export and scoring code, hashed before use.
