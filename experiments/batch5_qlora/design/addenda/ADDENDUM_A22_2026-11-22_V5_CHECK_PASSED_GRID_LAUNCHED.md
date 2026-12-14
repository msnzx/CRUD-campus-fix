# Batch 5 addendum A22 (2026-11-22, 17:20 ET): v5 GPU check PASSED; grid attempt 2 launched

This file is an addition to freeze batch5-v1. No hashed file was changed.

## 1. v5 GPU check (A20): PASSED

**Notebook:** private notebook `kakijarsheishvili/campusfix-batch5-v5check`, version 1. Anonymous page: 404.

**Timing:** pushed at 16:24 ET, queued for a GPU, and finished COMPLETE by 17:16 ET.

**Startup checks:**
- v5 `fb529ab0…`, the check script `fd24c5ea…` and `ENV_RECORD` `a1837b82…` all matched.
- The Kaggle image was `fc720c15…`, the same as the pilot and grid attempt 1.
- The version guard passed.

**Result:**

| Item | Result |
|---|---|
| Optimizer steps | 2 of 2 |
| Losses | 0.529, 0.423 |
| Training time | 56.8 s |
| Validation generations (v5 `score_val`) | **45 of 45 with no error**, 112.7 s |
| Compute dtype | fp16 |
| Visible GPUs | 1 |
| Peak GPU memory | 8.73 GB |

**Not used:** the weights were discarded, and the validation numbers are not reported or used.

**Archived** in `kaggle_runs/v5check_attempt1/`:

| File | sha256 |
|---|---|
| `V5CHECK_REPORT.json` | `8313a44368d1d6d3b95d223972d730dc5aceb306a322e86b4a2893a44f616dd2` |
| `campusfix-batch5-v5check.log` | `2a07cd7e46a3dcfdaafeddd9910543b561c963dc4c2d34b09bbeaa9338b5e8cb` |

## 2. Grid attempt 2 launched (v5, approved in A20)

**Notebook:** private notebook `kakijarsheishvili/campusfix-batch5-grid`, version 2. Runner `runner_grid_v5.py` `c9248ccf…`, unchanged since A16.

**Configurations:** all 4 frozen configurations, seed 20261121. The frozen selection rule is applied in the notebook.
