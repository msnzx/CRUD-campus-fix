# Batch 5 addendum A2 (2026-11-21): check, filter, split and sample results

This file is an addition to freeze batch5-v1. Addendum A1 (sha256 `4e5a4467…8590`) was written before this run.

**How it was run.** `scripts/batch5_check.py` was run once with `all`, after its hash was checked against A1 (`33f3d391…8179`, OK). The freeze verified OK.

**What did not happen.** No ticket text or label was edited. Nothing was trained and no model was run. After the run, the six raw files are still byte-identical to the owner's originals.

## Results

**Count and format check: PASS.**
- 300 tickets, 0 errors, no code-fence lines.
- Priorities 102/66/66/66, with every batch 17/11/11/11.
- All issue types appear at least 3 times.
- No personal-data or label-in-text flags.
- **8 tickets use the residence-lockout department exception** (`Door / Lock` → Residence Life), for the owner to confirm: G-003, G-038, G-046, G-125, G-153, G-203, G-249, G-253.

**Overlap filter: 0 dropped, 0 flagged.**
- Compared against the 489 evaluation texts.
- The highest token Jaccard was 0.378 and the highest character 3-gram Jaccard 0.424, both below the rule thresholds.
- There were no near-duplicates within the set.

**Split (seed 20261121):**

| Priority | Validation | Training |
|---|---|---|
| URGENT | 15 | 87 |
| HIGH | 10 | 56 |
| MEDIUM | 10 | 56 |
| LOW | 10 | 56 |
| **Total** | **45** | **255** |

**D8 sample (seed 20261121):** 60 tickets, 21 URGENT and 13 each of HIGH, MEDIUM and LOW, drawn across both splits.

**Integrity.** The output rows are the parsed raw objects, unchanged: re-serialized JSON with identical values, verified programmatically.

## Output hashes (`.campusfix-private/batch5_qlora_20261121/out/`)

| File | sha256 |
|---|---|
| `kept.jsonl` (300) | `3afb15a8599196bf28314c03acc29ba888e909cd68f21e620dbcdc3b5711fdc0` |
| `dropped.jsonl` (0) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `train.jsonl` (255) | `bec5f8c96f51e554983279d03103b51aaf84acd70b5ed7af59fc8f3bc505b4fb` |
| `validation.jsonl` (45) | `73191ba445141caba40c8f0e83b798afdd50e38c81eaef8a1cd3d0066613a32d` |
| `overlap_flags.csv` (header only) | `2f8b5fe798335066481590f12ff90af5505c25aa86115cf25a96199056bbf711` |
| `check_report.json` | `45aee89861b9ccbd597edd955a6289876b317b8ab0710fdfe5361a5fa1529c7d` |
| `filter_report.json` | `0991e4bb8766a6f323e75e3db4fe9770b333da4876d64ee48cbef3284aa20ce5` |
| `split_report.json` | `b48990c3fe8946d7e17d9632bb3b3903ce59ea4dfb80c174233284f00924b05f` |
| `review/D8_SAMPLE_60.csv` | `07603cc7a0d056cd5e633edff28b110cbb6395909149877116c2cc36e9f982ae` |
| `review/D8_SAMPLE_60.json` | `455dc0067eaaa6d99dee08f322008a94092ad11c938b745062d20d3438e7b9ed` |

## Next step (owner)

Fill in `D8_SAMPLE_60.csv`. Accept only if 0 of the 60 are WRONG. One or more WRONG triggers a full row-by-row review of all 300.
