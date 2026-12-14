# Batch 5 addendum A25 (2026-11-22, 21:08 ET): FT Ollama model created and both digests pinned

This file is an addition to freeze batch5-v1. No hashed file was changed. It was written **before** the FT smoke test. Nothing was scored.

**Owner statement, quoted:** "I allow `ollama create campusfix-b5-ft` for this step."

## FT Modelfile

| Item | Value |
|---|---|
| File | `ollama/campusfix-b5-ft.Modelfile` |
| sha256 | `5c0c5b09efe91467af0c66da468c3c8d16f78983bb682047bcb7deeea454aecf` |

- **It differs from B0's Modelfile (`4fcb33df…`, A23) in line 1 only:** the `FROM` path now points to the verified FT GGUF `61bf664e…`.
- The TEMPLATE and PARAMETER lines are the same pinned `template_and_params.txt` (`0831ce5d…`), with no SYSTEM line, as for B0.
- So `think: false` adds " /no_think" to the user message for both arms (A20 §3).

## FT Ollama model

- Created in Ollama 0.40.8 as `campusfix-b5-ft:latest`, digest **`d98f8ea880b604ee7ab80408d44ff68767587b288ce4ecc6e6ac43708d49e6f8`**.
- The `ollama show --modelfile` TEMPLATE and PARAMETER section is **byte-identical** between `campusfix-b5-b0` and `campusfix-b5-ft`, and matches the pinned file.

## Pins: `ollama/OLLAMA_MODELS.json` (sha256 `c2f79a58f5109a282d012f5bfdac0ab728c7bdec5f36d21bf8f903c62da5c925`)

| Arm | Model | Digest |
|---|---|---|
| B0 | `campusfix-b5-b0` | `facf5527986b4cf6a40cdc947a383cd4bef592397856ff599704c4b5b1c03484` |
| FT | `campusfix-b5-ft` | `d98f8ea880b604ee7ab80408d44ff68767587b288ce4ecc6e6ac43708d49e6f8` |

The scoring wrapper (`2414f503…`, A18) refuses to run if either live digest differs from these.

## Next

1. The FT smoke test, using the same script `077bd94a…` and the same 3 seeded **validation** tickets as B0.
2. Then stop. **No test case is scored** without the owner's go.
