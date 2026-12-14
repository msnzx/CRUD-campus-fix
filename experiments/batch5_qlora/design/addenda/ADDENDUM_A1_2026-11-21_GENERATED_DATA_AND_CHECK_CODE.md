# Batch 5 addendum A1 (2026-11-21): generated data received; checking code hashed before use

This file is an addition to freeze **batch5-v1** (`BATCH5_FREEZE_MANIFEST.json`, sha256 `8c8f34fc…3af`; it still verifies). No frozen file was changed. **This addendum was written before the checking code read any ticket.**

## 1. Generator record (as given by the owner)

- **Generator:** ChatGPT. The model label the owner saw is recorded verbatim as **`<Chatgpt -6 >`**.
  - This does not read like a standard ChatGPT model-picker name. The owner should confirm the exact label in a later addendum if possible.
- **Generated:** 2026-11-21. File timestamps are 20:09–20:20 local time.
- **Output:** six files, saved by the owner and copied **byte-for-byte** (checked with `cmp`):
  - from `Desktop\batch5_chatgpt\`
  - to `.campusfix-private/batch5_qlora_20261121/raw/`.

| File | sha256 |
|---|---|
| `chatgpt_batch1.jsonl` | `e49c1c38a039b1e78d4ce516d793d35a1b6fce6a51c56e3ea5a88718864bd5ff` |
| `chatgpt_batch2.jsonl` | `c0bb093d9329fa5a3caa701a79cb715368101a3b6ca2e669fef9fd48b3f48816` |
| `chatgpt_batch3.jsonl` | `ae0a9c00c922e2998b2f12873d882a47768ead72642d5cd7d8084759986d43af` |
| `chatgpt_batch4.jsonl` | `a73bca60a873bc6151a02968a21973a5a648365843493ddfefa560d8fd13d2d2` |
| `chatgpt_batch5.jsonl` | `3c27672ad76e6e1da322f9e516324f4e502791633e8bb85383b4c9df75ca929b` |
| `chatgpt_batch6.jsonl` | `f3e7eddba5641a3bc7445b5330c9fbee0ca70f17ee4a71e05caf478996e5c20f` |

## 2. Checking code

| File | sha256 |
|---|---|
| `.campusfix-private/batch5_qlora_20261121/scripts/batch5_check.py` | `33f3d391b8eba37c1448deee6ee999c805e785e6e356b87b4ee04086e4af8179` |

**Runtime.** Python 3.12.10, standard library only. The code trains nothing and calls no model.

**Pre-use test.** The code was tested only on a fabricated fixture of 300 fake rows in a temporary folder, plus the parts that read no tickets:
- the freeze check;
- parsing 32 issue types;
- loading the 489 evaluation texts;
- the allocation;
- the regexes.

**What it implements.** It implements the frozen rules without change, plus the fixed choices listed below.

| Step | Rule |
|---|---|
| `check` | 6 fields, all strings; IDs G-001 to G-300 in order, 50 per batch; each batch 17/11/11/11; totals 102/66/66/66; issue type in the 32 types of the frozen `ISSUE_TYPES.md`; department as mapped there; text 1–120 words; each issue type at least 3 times; `label_reason` not empty. **Any error stops the pipeline.** |
| `filter` | Drop an exact normalized match, or token-set Jaccard > 0.8, against the 489 evaluation texts (249 benchmark v2, 120 Experiment 2, 120 Experiment 3). Drop near-duplicates within the set, keeping the lower ID. Flag character 3-gram Jaccard ≥ 0.6 for owner review in `overlap_flags.csv`; flagged tickets are not dropped. |
| `split` | Seed 20261121; 15% stratified by priority (`round(0.15 × n)` per stratum, strata in the order URGENT, HIGH, MEDIUM, LOW). |
| `sample` | D8: 60 tickets, seed 20261121, stratified by priority with largest-remainder allocation (21/13/13/13 if none are dropped). Drawn from all kept tickets, training and validation alike. |

The similarity functions are copied verbatim from `experiments/finetune_data/generate_train.py` (token Jaccard) and Experiment 3's `exp3.py` (character 3-grams).

## 3. Choices fixed before any ticket was read (not covered by the freeze)

1. **Parsing.**
   - Blank lines and lines that are only a Markdown code fence are skipped and reported.
   - Any other line that is not JSON is an error. Nothing is repaired, and **no ticket text or label is ever edited**.
2. **Department.** For `Door / Lock`, `Residence Life` is accepted (the residence-lockout exception) and listed for the owner. Any other department mismatch is an error.
3. **Flags for the owner, which are not errors:**
   - possible personal data (an email or phone pattern);
   - a possible label in the text ("HIGH priority", "priority:").
4. **What counts as a wrong label in D8:** "WRONG" means the issue type, department **or** priority is wrong under r3.
5. **The sample spans both splits.** The split is computed on the *proposed* priorities. If the D8 rule triggers a full review and labels change, the split is **not** redrawn; any change is recorded in a later addendum.
