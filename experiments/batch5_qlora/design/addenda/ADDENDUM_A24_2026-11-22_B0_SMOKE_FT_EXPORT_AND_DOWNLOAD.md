# Batch 5 addendum A24 (2026-11-22, 21:00 ET): B0 smoke test passed; FT export complete and FT GGUF verified; FT Ollama model not yet created

This file is an addition to freeze batch5-v1. No hashed file was changed. Nothing was scored.

## 1. B0 smoke test: PASS

| Item | Value |
|---|---|
| Script | `ollama/batch5_smoke.py`, `077bd94a…` (A19), unchanged |
| Run | 19:15 ET, inside the allowed run window |
| Tickets | 3 seeded **validation** tickets (G-206, G-062, G-123) |
| Result | All 3 parsed, with priorities from the allowed set |
| Report | `ollama/SMOKE_campusfix-b5-b0.json`, sha256 `b48a3483e12fad351110e88475eca1584dcc51c444772cd84ad7111e1320922f` |

This is a format check only; its accuracy is not a result.

## 2. FT export: COMPLETE

**Notebook:** private CPU notebook `kakijarsheishvili/campusfix-batch5-export-ft`, version 1. Anonymous page: 404. It finished at 19:51 ET after 1,500.2 s, with no GPU.

**Matches B0:**
- `batch5_export.py` `dc2177a7…` hash OK.
- The image was `7de5e149…`, **the same CPU image as B0.**
- All library versions in `EXPORT_RECORD` equal B0's.
- llama.cpp b12627 / `225a5345…`.

**Input:** the selected adapter came from the grid output (`…/runs/lr0.0002_ep3/adapter`). The export script's hash check passed (`b520370a…`).

**Output:** `campusfix-b5-ft-q4_k_m.gguf`, sha256 `61bf664e7cfdeaccc15f869529881d3b16d43dfe823eabc916f5e1fcee673363`, 5,027,783,680 bytes.

## 3. FT GGUF download: verified

**Download:** 19:52 to 20:58 ET under the RAM watchdog. Free RAM was 9.38 GB at the start and never fell below 4.29 GB.

**Verification:** the local sha256 of `gguf/ft/export/campusfix-b5-ft-q4_k_m.gguf` is `61bf664e…`, which **equals the Kaggle record.**

## 4. Not yet done

**The FT Ollama model was not created.** Claude Code's permission system denied the `ollama create campusfix-b5-ft` call.

Waiting on the owner:
- the FT model and its digest pin in `ollama/OLLAMA_MODELS.json`;
- the FT smoke test.

The Modelfile that will be used is built the same way as B0's: `FROM <verified FT GGUF>` followed by `template_and_params.txt` (`0831ce5d…`).
