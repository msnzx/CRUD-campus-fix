# Batch 5 addendum A23 (2026-11-22, 19:15 ET): grid attempt 2 complete and selection made; B0 GGUF verified and B0 Ollama model created; FT export code hashed

This file is an addition to freeze batch5-v1. No hashed file was changed. It was written before the FT export and the B0 smoke test ran.

## 1. Grid attempt 2 (v5, A20/A22): COMPLETE at 19:13 ET

**Notebook:** private notebook `kakijarsheishvili/campusfix-batch5-grid`, version 2. Anonymous page: 404.

**Startup checks:**
- v5 `fb529ab0…` and `ENV_RECORD` `a1837b82…` hashes OK.
- The Kaggle image was `fc720c15…`, the same as the pilot.
- Each run began with epoch +0.0625 per update, so the effective batch was 16.
- No error.

**Validation results** (45 tickets, greedy decoding):

| Config | Priority acc. | Urgent recall | Issue-type acc. | Parse failures | Training s | Adapter sha256 |
|---|---|---|---|---|---|---|
| lr 1e-4, 2 ep | 0.9556 (43/45) | 1.0 | 0.9333 | 0 | 1105.5 | `58786bbe…` |
| lr 1e-4, 3 ep | 0.9778 (44/45) | 1.0 | 0.9333 | 0 | 1660.7 | `15aa28e3…` |
| lr 2e-4, 2 ep | 0.9778 (44/45) | 1.0 | 0.9556 | 0 | 1106.0 | `79143bb2…` |
| **lr 2e-4, 3 ep** | **1.0 (45/45)** | 1.0 | 0.9111 | 0 | 1647.2 | **`b520370a65350c0c9c7dc022849530aa3475934daaf158b3d85d6dc94319aa07`** |

**Selected by the frozen rule:** `lr0.0002_ep3`. It has the highest validation priority accuracy, so no tie-break was needed.

**Descriptive notes, not decisions:**
- The winner is at the validation ceiling (45/45). Validation cannot separate it further, and it says nothing about test performance.
- Run `lr0.0001_ep2`'s adapter hash differs from grid attempt 1's run 1 (`ccb5ec94…`), even though the seed is the same and the first-step loss is the same (0.5287). Its final training loss was also the same (0.0904). This reflects nondeterministic GPU kernels; attempt 1's adapter was never used.

**Archived** in `kaggle_runs/grid_attempt2/`. The adapter weights stay on Kaggle and are not downloaded; their hashes are in each `result.json`.

| File | sha256 |
|---|---|
| `batch5/SELECTION.json` | `f89573df0db012613014034bc9d9c1e76de7b312e3328cacf6e09bfca9556eae` |
| `campusfix-batch5-grid.log` | `c693744f6a4e6a6646a1547e60ccf97d2a9db5ae9d2e761c3457a801a0eca7b8` |
| `runs/lr0.0002_ep3/result.json` | `4b0f331d82f0e2ce5a51f9e1b561fc7dde6ca424344cd7d535fe0d895a3536c8` |
| `runs/lr0.0002_ep3/val_predictions.jsonl` | `63c58839919940b593e55a4ab9ce7d429d88902370e07708207c7aa9c56c4ad5` |
| `runs/*/adapter/adapter_config.json` (all four identical) | `554e2524990f5561350b6ddcc1df3f523a71f123abd4f3dce142ef4cd395f675` |

## 2. B0 GGUF download attempt 3: verified

**Download:** fresh, from 18:04 to 19:08 ET under the RAM watchdog. Free RAM was 10.13 GB at the start and never fell below 8.78 GB.

**Verification:**
- `gguf/b0/export/campusfix-b5-b0-q4_k_m.gguf` is 5,027,783,680 bytes.
- Its sha256 is `e24507b95a35ef1ed1c4cdbee531b6880aed237bce39a41cd52f8276218066e6`, which **equals the Kaggle record (A19).**

**Superseded files:** the two incomplete files from A19 and A21 were moved to `gguf/b0/superseded_partials/attempt1|2/`. They are never used.

## 3. B0 Ollama model

**Modelfile:** `ollama/campusfix-b5-b0.Modelfile`, sha256 `4fcb33df643378d3e7a4b6c61bac308769ad9095ba1c82961d3d2750d6216020`. It is `FROM <verified B0 GGUF>` followed by the pinned `template_and_params.txt` (`0831ce5d…`, A17) byte for byte.

**Model:**
- Created in Ollama 0.40.8, which was not updated, as `campusfix-b5-b0:latest`.
- Digest **`facf5527986b4cf6a40cdc947a383cd4bef592397856ff599704c4b5b1c03484`**.
- `ollama show --modelfile` shows the TEMPLATE and PARAMETER lines identical to the pinned file (token comparison).

**Pinned** in `ollama/OLLAMA_MODELS.json`. The FT entry is added after its export.

## 4. FT export: code hashed before use

**Runner:** `kaggle_runs/runner_export_ft.py`, sha256 `3f4c9551456252553182f9ab4576e502f969442c52223bf39710fa4c7fe012fe`.

**It is the B0 export runner with exactly two differences:**
1. The header comment.
2. The final command is `merged --name campusfix-b5-ft --adapter <lr0.0002_ep3 adapter> --adapter-sha256 b520370a…`.

**Unchanged:** it embeds the same `batch5_export.py` (`dc2177a7…`) and installs the same pinned packages. llama.cpp is pinned to b12627 / `225a5345…`, and the model revision is `b968826d…`. The export script refuses to run if the adapter hash differs.

**Notebook:** a new private CPU notebook, `kakijarsheishvili/campusfix-batch5-export-ft`, with the grid notebook's output attached as its input.

**Image (reading taken; the owner had not answered A19's question):**
- The notebook requests B0's CPU image `7de5e149…`, so the export environment matches B0 as closely as possible.
- If Kaggle runs a different image, that is recorded and the export is not rejected for it. The library versions are pinned either way.
