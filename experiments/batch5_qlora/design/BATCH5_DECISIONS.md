# Batch 5 decision sheet (D1–D13): owner answers recorded 2026-11-21

## Update 2026-11-21: open items closed by the owner

| Item | Owner decision |
|---|---|
| (a) D6 generator | **ChatGPT.** The model name and version are recorded at generation time. The package is in `generator_package/`. |
| (b) D8 | **Approved as proposed:** a seeded sample of 60; accept only if none is wrong; otherwise a full row-by-row review. |
| (c) D9 | **300 tickets: 102 URGENT and 66 each of HIGH, MEDIUM and LOW. NEEDS_REVIEW excluded.** Approved on 2026-11-21. |
| (d) D13 | **One seed, 20261121, for every step.** |
| (e) LoRA settings | **Approved on 2026-11-21.** Rank 16, alpha 32, dropout 0.05, all attention and MLP projections, paged AdamW 8-bit, effective batch 16; search over learning rates 1e-4 and 2e-4 × 2 or 3 epochs. |
| (f) Versions | **Pinned when the pilot run starts.** |
| (g) D1 | **No C-STEM; Kaggle only.** |

## Original sheet (as recorded earlier the same day)

These are the decisions for `BATCH5_FINETUNE_PREREGISTRATION_DRAFT.md`. **Nothing is frozen.** No data has been generated and no model has been run. Rows marked **OPEN** still need your answer before the freeze.

| # | Question | Options | My recommendation | **Owner decision** |
|---|---|---|---|---|
| D1 | Where will training run? | Kaggle · C-STEM lab | C-STEM if reliable, else Kaggle | **Kaggle.** C-STEM only if the lab staff confirm access. |
| D2 | Which base model? | Qwen3-4B · Qwen3-8B | Qwen3-8B | **Qwen3-8B** (QLoRA) |
| D3 | Which quantization for scoring? | Q4_K_M · other | Q4_K_M | **Q4_K_M** |
| D4 | Include a distilled arm? | No · Yes | No, for now | **No distilled arm in Batch 5.** Distillation becomes **Batch 5B**, with its own preregistration. |
| D5 | Apply the G1 guard? | No · All arms | No | **No guard** |
| D6 | Who writes the training tickets? | (a) existing 400 · (b) different-family generator · (c) teammates · (d) mix | (b), or (d) | **(b) A different-family generator: not Qwen, and not Claude Opus 5.5.** **OPEN:** which model. The owner is asked before anything is generated. |
| D7 | Which rubric do labels follow? | r3 · map r2 to r3 | r3 | **r3** (`RUBRIC.md` + `RUBRIC_r3_ADDENDUM.md`) |
| D8 | How are labels approved? | Row-by-row · seeded sample with a stop rule | Row-by-row | **Seeded sample with a stop rule.** **OPEN:** approve the proposal below. |
| D9 | How many tickets, with what balance? | Your number | Set from your review budget | **About 300, at least one third URGENT.** **OPEN:** the exact number and the split of the rest. |
| D10 | What fraction is held out for validation? | Your fraction | Fixed, seeded | **15%, seeded**, stratified by priority |
| D11 | What is the primary metric? | (a) priority accuracy, all 120 · (b) wording errors | (a) | **(a) Priority accuracy on all 120 cases** |
| D12 | How strict is urgent recall? | 0 fewer · at most 1 fewer | 0 fewer | **Zero fewer urgent found** than the baseline, out of 52 |
| D13 | What seeds, and how many runs? | 1 seed · several seeds | 1 seed | **One training seed**, with a declared limitation. **OPEN:** the seed values (assigned at freeze). |

## D8 proposal (awaiting owner approval)

**Sample.** Draw a seeded random sample of **60** of the ~300 approved-candidate tickets, stratified by proposed priority. With ~300 tickets this is about 20%.

**Stop rule.**
- **Accept only if 0 of the 60 labels are wrong.**
- **One or more wrong labels** triggers a **full row-by-row review of every ticket**. The wrong labels are corrected by you, and only you. Tickets are never rewritten to fit their label.

**Why.** If the true label error rate were 5%, a clean sample of 60 would occur by chance only 0.95⁶⁰ ≈ 4.6% of the time. Accepting therefore gives about 95% confidence that the error rate is below 5% (the rule of three: 3/60 = 5%).

**Smaller alternative:** 45 tickets, accept on 0 wrong. This gives about 90% confidence (0.95⁴⁵ ≈ 9.9%).

The figures are arithmetic only, not measurements.
