# Batch 5 addendum A19 (2026-11-21, 23:45 ET): B0 GGUF built on Kaggle; local download stopped by low memory; smoke test not run

This file is an addition to freeze batch5-v1. No hashed file was changed.

## 1. B0 export: COMPLETE

**Notebook:** private CPU notebook `kakijarsheishvili/campusfix-batch5-export-b0`, version 1. Anonymous page: 404. Server metadata: `is_private: true`, `enable_gpu: false`.

**Startup:** `batch5_export.py` hash OK (`dc2177a7…`), and llama.cpp was checked out at `225a5345…` (b12627).

**Pipeline:** Qwen3-8B `b968826d…` loaded in bf16 → `save_pretrained` → `convert_hf_to_gguf` bf16 (15,623.18 MiB) → `llama-quantize Q4_K_M` (4,789.19 MiB, 4.90 bits per weight). **1,408 s on CPU, no GPU used.**

| Output | Value |
|---|---|
| `campusfix-b5-b0-q4_k_m.gguf` | sha256 **`e24507b95a35ef1ed1c4cdbee531b6880aed237bce39a41cd52f8276218066e6`**, 5,027,783,680 bytes |

**Export environment:**

| Item | Value |
|---|---|
| Kaggle CPU image | `sha256:7de5e149…` (different from the GPU image `fc720c15…`) |
| Python | 3.13.18 |
| torch | 2.11.0+cpu |
| transformers | 5.24.0 |
| peft | 0.22.0 |
| gguf | 0.19.0 |
| numpy | 2.5.5 |

The FT export must use the same script and pins. Whether to force the same CPU image is noted for the owner.

**Archived** in `gguf/b0/`:

| File | sha256 |
|---|---|
| `EXPORT_RECORD.json` | (as above) |
| `campusfix-batch5-export-b0.log` | — |

## 2. Local download: STOPPED, not complete

- At 23:43 ET, Claude Code stopped the background download because the machine was critically low on memory. **It was not restarted.**
- What is on disk: `gguf/b0/export/campusfix-b5-b0-q4_k_m.gguf` holds **only 258,998,272 of 5,027,783,680 bytes**, next to a `.kaggle-partial` marker. **This file is incomplete and must not be used.** Re-download it and check it against `e24507b9…`.
- Free RAM afterwards: 3.00 GB. That is below the 4 GB start gate the design reuses from Experiment 3.

## 3. Not done because of section 2

- No B0 Ollama model was created and no digest was pinned.
- The B0 smoke test did not run.

The smoke-test script was hashed before any use and **has not been run**:

| File | sha256 |
|---|---|
| `ollama/batch5_smoke.py` | `077bd94ae237bbb954596cb2906de945d07ac31d8b8d83fe6d1bde5c01146ffd` |

It uses 3 seeded **validation** tickets (seed 20261121) and Experiment 3's C0 payload (think false, temperature 0). It is gated on the run window and on at least 4 GB free.
