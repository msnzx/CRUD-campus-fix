# Batch 5 addendum A20 (2026-11-22, 16:30 ET): v5 approved; v5 GPU check before the grid; " /no_think" decision; secondary comparison declared

This file is an addition to freeze batch5-v1. No hashed file was changed. It was written and hashed **before** the GPU check ran and before any scoring.

## 1. v5 approved

**Owner statement, quoted:** "I approve v5 (the autocast fix in score_val)."

**Approved by:** Akaki Jvarsheishvili (owner), 2026-11-22.

| Item | Value |
|---|---|
| Training code | `kaggle/batch5_train_v5.py`, sha256 `fb529ab0556ef248e6415e956691c13830e84a463b6b6c9837170b99a16a5e79` (A16) |
| Grid runner | `kaggle_runs/runner_grid_v5.py`, sha256 `c9248ccfa94ea5a428461abd6fa68ffac8db96ea33c1f1d0c83aa3e538cc7cd4` (A16) |

**The change from v4 is one line:** validation generation in `score_val` runs under `torch.autocast(device_type="cuda", dtype=compute_dtype())`, which is fp16 on the T4. **No frozen setting changes.**

**Cause of grid attempt 1** (stated for the record): a bug in our own code. `score_val` did not reproduce the precision context used in training. It was not a library bug and not Kaggle infrastructure.

## 2. v5 GPU check, required by the owner before the full grid

**Owner instruction:** run a minimal GPU check of the SAME v5 code (2 training steps, then the validation generation) as another pilot-style attempt, record it, and launch the grid only if it passes.

**The check code calls v5's own functions, unchanged.** It never uses a modified copy of v5.

| File | sha256 |
|---|---|
| `kaggle/batch5_v5check.py` | `fd24c5ea7c614ed63e9d9ca195c456079ac41675ec7bc111cab6b6ee05570881` |
| `kaggle_runs/runner_v5check.py` | `edc64e037fbe9694e9bd970b0bc059a009b2157d00e7988542fba71a04e4f689` |

**What it does:**
1. Verifies the v5 hash and the pilot `ENV_RECORD` (`a1837b82…`).
2. Installs the same pinned packages as the grid runner and applies the same version guard and model commit (`b968826d…`).
3. Calls v5's `load_model`, then `make_trainer` (lr 1e-4, `max_steps=2`, the frozen effective batch of 16 enforced), then `trainer.train()`.
4. Calls v5's `score_val` on all 45 validation tickets. This is the exact function that crashed in grid attempt 1.

**Pass rule:** exactly 2 optimizer steps are done and 45 validation generations complete without error.

**What is not kept:**
- The weights are discarded and no adapter is saved.
- The validation numbers are a crash check only. They are not reported and not used for selection.

**Where it runs:** a new private GPU notebook, `kakijarsheishvili/campusfix-batch5-v5check` (T4, one GPU used, internet on, dataset `kakijarsheishvili/campusfix`). The test set is not present.

**Failure handling:**
- An infrastructure-only failure (timeout, session limit, network) is retried once with identical settings and recorded.
- Any other failure: stop and record the log. The grid is not launched.

## 3. " /no_think" decision for the primary scoring (owner decision, recorded before any scoring)

**Owner statement, in substance:** the primary Batch 5 scoring keeps " /no_think" for both arms, exactly as in Experiment 3's C0 call.

**What the primary scoring does:**
- Ollama 0.40.8 with the library `qwen3:8b` template and parameters (`0831ce5d…`, A17), `think: false`.
- The user message therefore ends with " /no_think", and the empty `<think>` block is present.
- This applies to both B0 and FT. The scoring wrapper (`2414f503…`, A18) is unchanged.

**Basis:** this is the frozen-text reading. The preregistration says scoring uses "the same C0 prompt, JSON format and scorer as Experiment 3", and Experiment 3's C0 call used `think: false` with this template.

**Declared limitation:**
- FT was trained on prompts without " /no_think" (HF Qwen3 template, `enable_thinking=False`). It is scored with the suffix.
- B0 is scored in Qwen3's own soft-switch format.
- The owner's reading is that this mismatch can only disadvantage the fine-tuned model. A FT advantage under the primary scoring would therefore not be caused by the prompt gap.
- The direction is expected, not measured.

## 4. Secondary comparison: declared now, descriptive only

**Purpose:** a descriptive comparison of both arms with a custom TEMPLATE that does not add " /no_think".

**Template:**
- It is the library template (A17) with only the user-message suffix block removed, so `{{ .Content }}<|im_end|>`.
- The empty `<think>` block for `think: false` is kept.
- With `think: false`, this matches the training prompt format.

| File | sha256 |
|---|---|
| `ollama/SECONDARY_no_suffix.Modelfile.fragment` | `a84498138d0bb7fc9b3e7446d826105d8246d87a6951d1fe723ab83dbd4b342f` |

Its `FROM` line is the `ollama show` output and is replaced by each arm's GGUF.

**Rules:**
- No pass or fail, and **no effect on the primary verdict.**
- It runs **only after** the primary scoring is complete, and only if the setup stays simple: two extra Ollama models from the same GGUFs plus this template, with the same payload otherwise.
- Its results are reported separately and labelled descriptive.
- Running it on the 120 test cases, like the primary scoring, needs the owner's go.
- If its setup needs more than that (for example, wrapper changes beyond selecting the model name and digest), it is recorded as not run.

## 5. Continuation

The pipeline continues from step 1 under the same overnight rules:
1. v5 check.
2. Grid and selection.
3. FT export with the same script and pins.
4. GGUF downloads verified against their hashes.
5. Ollama models with pinned digests.
6. 3-ticket validation smoke tests.

**Owner's added gate:** at least 4 GB of free RAM before the B0 download. If it is not met, stop and report.

**Stop before any scoring of the 120 Experiment 3 test cases.**
