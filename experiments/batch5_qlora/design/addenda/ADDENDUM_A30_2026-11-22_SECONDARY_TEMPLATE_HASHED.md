# Batch 5 addendum A30 (2026-11-22, 21:26 ET): secondary no-suffix comparison, template and code hashed before any model is created or run

This file is an addition to freeze batch5-v1. No hashed file was changed. It was written **before** the secondary models were created and before any secondary test-set call.

**Owner statement, quoted:** "go: secondary comparison without /no_think for both arms, descriptive only, as declared." It is recorded in `scoring_secondary/GO_OWNER.json`, sha256 `e6bde43c935e355af4f0da6806fffb7e879612a687d389deee4bbc392b581b8f`.

**Status:** descriptive only. There is **no pass or fail**, and **no effect on the primary verdict** (A29, SUCCESS).

## Custom template: identical for both arms

| File | sha256 |
|---|---|
| `ollama/template_and_params_no_suffix.txt` | `f15e400b3f196f1e60111084b2f50e0181f73f455bdd3ee09747efe4ce90325b` |

**How it was made:** it is the primary `template_and_params.txt` (`0831ce5d…`) with one change. The 8-line user-suffix block (`{{- if and $.IsThinkSet … /think … /no_think … {{- end }}`) is replaced, so the user turn is `{{ .Content }}<|im_end|>`.

**Kept unchanged:**
- the empty `<think>\n\n</think>\n\n` block for `think: false`;
- every PARAMETER line;
- no SYSTEM line, as before.

**Effect:** with `think: false`, the prompt now has the training format (HF Qwen3 template, `enable_thinking=False`).

**Relation to A20's fragment:** A20 hashed a fragment made from the full `ollama show` output (`a8449813…`). This file applies the same edit to the pinned template file the primary models use, so the two arms differ from their primary models only in that block.

## Modelfiles

The two Modelfiles are **byte-identical except for line 1**, the `FROM` path to the verified GGUF.

| File | sha256 | GGUF |
|---|---|---|
| `ollama/campusfix-b5-b0-nosuffix.Modelfile` | `e82fe9c4b6b3337f26e1843707f7912c8045fc05b5c0c98f26646f0199f2b2af` | B0 `e24507b9…` |
| `ollama/campusfix-b5-ft-nosuffix.Modelfile` | `d829f4c9a1cd557abe9d165ff24d28ea6a7c54acefdb85b8b4c34f7dc9c6d778` | FT `61bf664e…` |

## Wrapper for the secondary run

| File | sha256 |
|---|---|
| `scoring_secondary/batch5_score_secondary.py` | `fe92628c20c0ddd4178180dd0e1a326db5862e8645766b878d120424552b624f` |

**Its only difference from the primary wrapper** (`2414f503…`) is line 37, which selects the model file: `ollama/OLLAMA_MODELS_SECONDARY.json` instead of `OLLAMA_MODELS.json`. That is the "model name and digest" selection A20 §4 allows.

**Everything else is the same:** the C0 payload with `think: false`, the gates, the run window, the memory guard and append-only records.

**Outputs stay separate:** `scoring_secondary/raw/`, `scoring_secondary/results/` and `scoring_secondary/run_batch5.log`. Nothing is written into the primary `scoring/` folder.

**The wrapper's `score` command prints its usual criteria block. For the secondary run it is ignored:** only the descriptive metrics are reported.

## Order

1. Create `campusfix-b5-b0-nosuffix` and `campusfix-b5-ft-nosuffix` in Ollama 0.40.8.
2. Pin both digests in `OLLAMA_MODELS_SECONDARY.json` and record them in an addendum.
3. Run B0, FT, B0, FT in chunks of 60.
4. Check that the raw records are append-only.
