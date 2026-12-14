# Batch 5 addendum A28 (2026-11-22, 21:10 ET): scoring attempt 1 made zero test-set calls (wrong Python interpreter); rerun with Experiment 3's interpreter

This file is an addition to freeze batch5-v1. No hashed file was changed.

## What happened

Scoring attempt 1 ran at 21:10 ET under the system Python.

**All gates passed first:**
- `verify`: batch5-v1 OK, Experiment 3 test set OK, C0 prompt OK, models pinned.
- `GO_OWNER.json` was present.

**Then both arms stopped at import:** `from app import classify` raised `ImportError: cannot import name 'Client' from 'supabase'`. The system Python has no `supabase` package, so the repository's `supabase/` folder was picked up as a namespace package instead.

**No test case was sent to any model.** The raw folder `scoring/raw/` was never created, and no record exists.

## Cause and fix

**Cause:** an operator error. I launched the run with the wrong interpreter.

**Fix:** Experiment 3 ran every arm with `scratchpad/exp2env/Scripts/python.exe` (Python 3.12.10) and `-X utf8`. The rerun uses that same interpreter and flag.

**Unchanged:** the code, the models, the payload and the gates.
