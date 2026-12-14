# Batch 5 addendum A17 (2026-11-21, 23:10 ET): overnight work; export code hashed before use; llama.cpp pinned

This file is an addition to freeze batch5-v1. No hashed file was changed. It was written **before** the export code ran.

## 1. Reading of the owner's overnight instruction (unattended)

**The instruction said "Batch 5 grid training is running on Kaggle (approved)". That is not the state of the run:**
- grid attempt 1 ended in **ERROR** at 22:34 ET (addendum A16);
- the fix, v5, was **proposed but not approved**;
- no grid is running.

**Reading taken:**
- v5 has not been approved, and the overnight rules say a non-infrastructure failure means "stop and record". So **the grid is not rerun and v5 is not used.** There is no fine-tuned adapter, no selection, and **no FT GGUF or FT Ollama model** tonight.
- The steps that do not depend on the grid and do not touch the test set are done:
  - the export pipeline, run for **B0 only**;
  - the B0 GGUF and Ollama model, with a 3-ticket **validation** smoke test if the run-time gates allow it;
  - the scoring wrapper, tested on fake data only.
- **The 120 Experiment 3 test cases are not scored, and neither arm is run on them.**

## 2. llama.cpp pin

| Item | Value |
|---|---|
| Release tag | **`b12627`** |
| Commit | **`225a5345bbb0e0c70859af5441ba922beb666fcf`** (latest release tag on `github.com/ggml-org/llama.cpp`; equal to HEAD at 23:05 ET) |
| Built | `llama-quantize` only, CPU |
| Conversion | `convert_hf_to_gguf.py` from the same commit |

## 3. Export code (hashed before use)

| File | sha256 |
|---|---|
| `kaggle/batch5_export.py` | `dc2177a72bc4ae08dcee1499ce22be550371f36df86d9ebcb66e464508963532` |
| `kaggle_runs/runner_export_b0.py` | `0f548bf1028a1ff36d44df72b5b5c68f4ddd1e1c53a3510b29f2748511768730` |

**The pipeline is the same for both arms** (the design's fair-comparison rule):
1. Load Qwen3-8B at `b968826d…` in **bf16** on the CPU (the checkpoint's own dtype).
2. FT only: merge the adapter (`merge_and_unload`).
3. `save_pretrained`.
4. `convert_hf_to_gguf --outtype bf16`.
5. `llama-quantize Q4_K_M` (D3).

**Guards in the export code:** it refuses to run if the model revision, the llama.cpp commit or (FT only) the adapter hash differs. It generates no text.

**Notebook:** a new private, CPU-only notebook, `kakijarsheishvili/campusfix-batch5-export-b0`, with internet on. It uses no GPU quota. The pinned transformers 5.24.0, peft 0.22.0, accelerate 1.16.0, huggingface_hub 2.4.0 and safetensors 0.8.0 are installed.

## 4. Ollama

- **Version:** 0.40.8, as installed and as pinned in Experiment 3. **It will not be updated.**
- **Template and parameters:** both Batch 5 Ollama models reuse the exact `TEMPLATE` and `PARAMETER` lines of the library `qwen3:8b` that Experiment 3 used. They are saved in `ollama/template_and_params.txt`, sha256 `0831ce5d0b7dd4b7dc2435b45cae4e5d1feef81244f36dc0f8d08cc09ecd2f39`; the full `ollama show` output is in `ollama/qwen3_8b_library.Modelfile`.

## 5. Finding for the owner (not decided here)

**The prompts in training and scoring differ by one token sequence.** With `think: false`, Ollama's `qwen3:8b` template appends **" /no_think"** to the last user message, in addition to the empty `<think>` block. The training prompts (HF Qwen3 template, `enable_thinking=False`) have the empty block but **not** " /no_think".

| | Training prompt | Scoring prompt (Ollama) |
|---|---|---|
| Empty `<think>` block | yes | yes |
| " /no_think" after the user message | no | yes |

- B0 and FT would both be scored with the same Ollama template, so the comparison stays paired. But FT sees a small mismatch between training and scoring that B0 does not.
- **Owner decision before scoring:** keep the Experiment 3 template, which is the current plan and is recorded as a limitation, or approve a template change for both arms.
