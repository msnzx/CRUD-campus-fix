# Batch 5 addendum A21 (2026-11-22, 16:50 ET): B0 GGUF download stopped again by the RAM watchdog

This file is an addition to freeze batch5-v1. No hashed file was changed.

## Download attempt 2

| Event | Value |
|---|---|
| Start | 16:24:55 ET, free RAM 6.85 GB (passed the owner's 4 GB gate) |
| Watchdog | A script in the Claude Code scratchpad, `dlwatch/dl_watch.py`. It kills the download if free RAM falls below 2 GB. |
| Stop | 16:49:51 ET. Free RAM was 0.23 GB, so the watchdog killed the download. |
| On disk | `gguf/b0/export/export/campusfix-b5-b0-q4_k_m.gguf`, **1,857,028,096 of 5,027,783,680 bytes. Incomplete; do not use.** |

**Memory after the stop:**
- 2.34 GB free.
- The largest process was `javaw` at 6.63 GB working set. It is not part of this pipeline, and it was not touched.

## Superseded file

`gguf/b0/export/campusfix-b5-b0-q4_k_m.gguf` (259 MB, A19) is incomplete. It is superseded and must not be used.

## Status

- **Owner rule:** "Free RAM must be at least 4 GB before the B0 download; if it is not, stop and tell me." The download has stopped and the owner has been told.
- **Kaggle steps continue unchanged:** the v5 check, then the grid if the check passes. They do not use this laptop's RAM.
- **No Ollama model has been created and no smoke test has run.** Nothing was scored.
