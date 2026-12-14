# Batch 5 addendum A29 (2026-11-22, 21:25 ET): primary scoring complete. Preregistered verdict: SUCCESS

This file is an addition to freeze batch5-v1. No hashed file was changed.

**SYNTHETIC/RESEARCH-ONLY.** These are the frozen Experiment 3 cases, already used once. This is not real-world accuracy and not release evidence.

## Run

**Setup:**
- Wrapper `2414f503…`, unchanged.
- Interpreter: Experiment 3's `exp2env` (Python 3.12.10) with `-X utf8` (A28).
- Ollama 0.40.8. The digests were checked against the pins (A25) before every chunk.
- Payload: C0, with `think: false`, so " /no_think" is kept (A20 §3).

**Chunks** (60 cases each; failures, which the preregistered rule counts, were 0):

| Chunk | ET |
|---|---|
| B0, 1st | 21:11–21:13 |
| FT, 1st | 21:14–21:16 |
| B0, 2nd | 21:17–21:19 |
| FT, 2nd | 21:20–21:22 |

**Append-only check:** the first 60 lines of each raw file still hash to the values recorded after the first chunk (`8b1ed93e…`, `98cc69ad…`).

| File | sha256 |
|---|---|
| `scoring/raw/eval_B0.jsonl` (120) | `944ac31155dfb3a18e349fa6a5495fc13c60e1ee2aa0e881edf78332a9251770` |
| `scoring/raw/eval_FT.jsonl` (120) | `c666d3253364f5a456e657c73c495be7089c425965e0e459b0b1176af1733a15` |
| `scoring/results/report_batch5.json` | `a5fa2baade4814223d81e3cc00de76d2d6621ae4b42245bf9bca2965e78695a0` |

## Preregistered criteria (FT against B0)

| Criterion | B0 | FT | Pass |
|---|---|---|---|
| H1 priority accuracy, exact McNemar | 53/120 (44.2%) | 64/120 (53.3%) | **yes**, 16–5, p = 0.0266; diff 95% CI [+1.7, +16.7] pts |
| S1 urgent found | 37/52 | 37/52 | yes (no change) |
| S2 false alerts | 6/68 | 4/68 | yes (−2) |
| S3 plain-case priority accuracy | 37/60 | 45/60 | yes (+13.3 pts) |
| S4 failures | 0 | 0 | yes |
| S5 mean latency | 2.544 s | 2.546 s | yes (ratio 1.001) |

**Verdict: SUCCESS**, "improved on synthetic, sample-approved cases".

## Descriptive only (no pass or fail)

| Measure | B0 | FT |
|---|---|---|
| Wording errors | 44/60 | 40/60 |
| Pair consistency | 0.467 | 0.433 |
| Issue-type accuracy | 0.758 | 0.808 |
| Department accuracy | 0.833 | 0.833 |
| Urgent cases predicted LOW | 1 (EX3-044) | 0 |

- Urgent recall is identical, 0.712 in both arms. Its difference CI is [−5.8, +5.8] pts.
- The FT gain is concentrated in plain cases (+8 correct). On the manipulated cases, FT made 40 wording errors against 44 for B0.

## Limitations (declared earlier, restated)

- The test cases were used before, in Experiment 3.
- FT was trained without " /no_think" but scored with it (A20 §3).
- The training data is synthetic (GPT-6, A3).
- The grid winner reached the validation ceiling (A23).

## Not run

The secondary no-suffix comparison (A20 §4) still needs its own owner go.
