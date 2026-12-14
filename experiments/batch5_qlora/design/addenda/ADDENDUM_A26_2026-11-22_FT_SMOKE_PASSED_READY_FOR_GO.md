# Batch 5 addendum A26 (2026-11-22, 21:10 ET): FT smoke test passed; pipeline stopped before scoring

This file is an addition to freeze batch5-v1. No hashed file was changed. **No test case was scored, and neither arm was run on the 120 Experiment 3 cases.**

## FT smoke test

| Item | Value |
|---|---|
| Script | `ollama/batch5_smoke.py`, `077bd94a…`, unchanged |
| Run | 21:08 ET, inside the allowed run window |
| Tickets | The same 3 seeded **validation** tickets as B0 (G-206, G-062, G-123) |
| Result | All 3 parsed, with priorities from the allowed set |
| Report | `ollama/SMOKE_campusfix-b5-ft.json`, sha256 `81240c9fb244e33ab48b1f2b8d6d4d9335d94a0cf31fb475da1e224247885441` |

This is a format check only; its accuracy is not a result.

## State

Both arms are built, verified and pinned (A23, A25). Scoring waits for the owner's go, which creates `scoring/GO_OWNER.json`.
