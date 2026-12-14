# Batch 5 addendum A32 (2026-11-22, 21:45 ET): secondary no-suffix comparison. DESCRIPTIVE ONLY

This file is an addition to freeze batch5-v1. No hashed file was changed.

**No pass or fail, and no effect on the primary verdict (A29, SUCCESS).**

**SYNTHETIC/RESEARCH-ONLY:** these are the Experiment 3 cases, used before.

## Run

**Setup:**
- Models and template as in A30 and A31.
- Wrapper `fe92628c…` under the `exp2env` interpreter with `-X utf8`.
- Ollama 0.40.8.

**Chunks:** B0, FT, B0, FT, 60 cases each, from 21:27 to about 21:40 ET. There were 0 failures.

**Append-only check:** the first 60 lines of each final raw file hash to the values recorded after chunk 1, `337d34a0…` (B0) and `8a2b641f…` (FT). Both OK.

**Primary files untouched:** the primary raw records (`944ac311…`, `c666d325…`) and the primary report (`a5fa2baa…`) are unchanged.

| File | sha256 |
|---|---|
| `scoring_secondary/raw/eval_B0.jsonl` (120) | `2cdfb9f0cf78d6979b4a0f62fe1c45209e3150f3248d969dfd15a805124f86bb` |
| `scoring_secondary/raw/eval_FT.jsonl` (120) | `15f0de0381f03b0dbcd40ec0e3618cc266817db2c19df206a28d0f0eda1ae43d` |
| `scoring_secondary/results/report_batch5.json` | `c1bbe6007796a73758612ef4f420773c4cd8b0fc8f68255da5add16c07abcb22` |

The wrapper's criteria block in that file is ignored for this run, as declared in A30.

## Results (descriptive), with the primary run beside them

| Measure | B0 no-suffix | FT no-suffix | B0 primary | FT primary |
|---|---|---|---|---|
| Priority accuracy | 52/120 (43.3%) | 64/120 (53.3%) | 53/120 | 64/120 |
| Urgent recall | 36/52 (69.2%) | 36/52 (69.2%) | 37/52 | 37/52 |
| Wording errors | 45/60 | 40/60 | 44/60 | 40/60 |

Other secondary figures, also descriptive:

| Measure | B0 | FT |
|---|---|---|
| False alerts | 7/68 | 4/68 |
| Plain-case accuracy | 37/60 | 45/60 |
| Mean latency | 2.541 s | 2.538 s |

**Discordant pairs:** FT alone correct on 17 cases, B0 alone on 5.

**Reading, descriptive:** removing " /no_think" changed each arm by at most one case on each of these measures. FT's priority accuracy and wording errors were the same in both runs.
