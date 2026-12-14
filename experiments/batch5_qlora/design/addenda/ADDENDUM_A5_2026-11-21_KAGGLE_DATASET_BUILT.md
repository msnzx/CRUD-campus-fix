# Batch 5 addendum A5 (2026-11-21): Kaggle dataset built

This file is an addition to freeze batch5-v1. Addendum A4 hashed the code before this run.

**How it was built.** `kaggle/build_kaggle_data.py` (`004ede6a…fee7`, matched A4) was run once, locally. No model was run.

**What it did:**
- rebuilt the C0 prompt, which matched `bd9ec1c9…`;
- checked that the tickets and labels in the built files equal `out/train.jsonl` and `out/validation.jsonl`, unchanged;
- did not include any test case.

## Output (`.campusfix-private/batch5_qlora_20261121/kaggle/dataset/`)

| File | Rows | sha256 |
|---|---|---|
| `train_chat.jsonl` | 255 | `5ac3090c1a292f2f62fab6a72bcd5b9069c2a2041c9ad9f47071fa4aae254d36` |
| `validation_chat.jsonl` | 45 | `658b0b7953f54ac251b0320eae12d458d15b8933729abecf26189deeecee5a68` |
| `DATA_MANIFEST.json` | — | `9100f71095b0adb478367fd59279dcb7d85b6803ce76261ce9fd07df94df3ee2` |

## Next: the pilot (owner, on Kaggle)

1. **Upload the dataset.** Upload these three files as a **private** Kaggle dataset.
2. **Create the notebook.** Create a notebook with a GPU and internet on, and attach the dataset.
3. **Upload the script.** Upload `kaggle/batch5_train.py` and check that its sha256 is `eaf76c5e…2566`.
4. **Install packages.** Install transformers, peft, bitsandbytes, accelerate and datasets. Whatever versions get installed are recorded by the pilot and then pinned.
5. **Run the pilot:** `python batch5_train.py pilot --data /kaggle/input/<dataset> --revision main`
6. **Bring back** `pilot/ENV_RECORD.json` and `pilot/PILOT_REPORT.json`. The pinning addendum is written from them **before the grid runs**.
