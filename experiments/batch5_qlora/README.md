# Batch 5 (QLoRA fine-tuning of Qwen3-8B): reproducibility copy

> **SYNTHETIC / RESEARCH-ONLY.** This is not real-world accuracy and not release evidence. The report is `results/primary/REPORT_batch5.md`.

This folder holds **byte-identical copies** of the Batch 5 design (freeze `batch5-v1`), addenda A1–A32, code and result records. The originals live in the design folder and in the private, gitignored `.campusfix-private/batch5_qlora_20261121/`, and they were not modified.

**Verification:** every file below was checked equal to its original. The frozen design files also match `design/BATCH5_FREEZE_MANIFEST.json` (sha256 `8c8f34fc…3af`).

**Line endings:** the folder is stored byte-exact (`.gitattributes`: `* -text`).

## Result

- **Primary verdict: SUCCESS** (A29).
  - FT got 64/120 priority correct, against B0's 53/120. McNemar 16–5, p = 0.0266.
  - S1–S5 all pass.
- **Secondary no-suffix comparison** (A32), descriptive only:
  - B0 52/120, FT 64/120.

## Not included (private, uncommitted)

- **Data:** the training and validation tickets, the raw generator output, the Kaggle dataset files and the validation predictions.
- **Experiment 3 test material:** the cases, labels, approval and raw scoring records, for both the primary and the secondary run.
- **Model files:** the GGUF files and the LoRA adapters. Only their hashes are recorded here.
- **Logs** and Kaggle credentials.

## How it runs

- **Training and export** run on Kaggle through the runners in `code/kaggle_runs/`, which embed the hashed scripts.
- **Scoring** (`code/scoring/batch5_score.py`):
  - It reuses Experiment 3's frozen `exp3.py` and the production `backend/app/classify.py` from branch `exp3-reproducible`, which this branch builds on.
  - It resolves its paths relative to its original private location, so run it from there.
  - Use Experiment 3's interpreter (Python 3.12.10) with `-X utf8`.
  - Ollama 0.40.8, run only outside 09:00–16:15 America/New_York.

## Files and sha256

| File | sha256 |
|---|---|
| `code/kaggle/batch5_export.py` | `dc2177a72bc4ae08dcee1499ce22be550371f36df86d9ebcb66e464508963532` |
| `code/kaggle/batch5_train.py` | `eaf76c5e98f2fcba01ac32495ee1045fec1a25a787cf272b4309f9aa8fc62566` |
| `code/kaggle/batch5_train_v2.py` | `7aa3f3f0979e2676fbbdebdb7b94e3c76681d0d27e64e7437f6d49f7f10d71d8` |
| `code/kaggle/batch5_train_v3.py` | `db457d87e8dbc092ca874f4f5ca81899d1aa273add1584932b1312888404aade` |
| `code/kaggle/batch5_train_v3b.py` | `6946f2d3b5c7f5b4216ee75de5bd30cd0ef59ed02be88b256b4e7b11a94cf08f` |
| `code/kaggle/batch5_train_v4.py` | `43a348f83f529afa7f868263a992e1e456f46e09e63ece0b123e40c99827bbc8` |
| `code/kaggle/batch5_train_v5.py` | `fb529ab0556ef248e6415e956691c13830e84a463b6b6c9837170b99a16a5e79` |
| `code/kaggle/batch5_v5check.py` | `fd24c5ea7c614ed63e9d9ca195c456079ac41675ec7bc111cab6b6ee05570881` |
| `code/kaggle/build_kaggle_data.py` | `004ede6adbf78b2b6bc813615bdbe3669ca2ae9a7042d938d0396ad44009fee7` |
| `code/kaggle_runs/runner_export_b0.py` | `0f548bf1028a1ff36d44df72b5b5c68f4ddd1e1c53a3510b29f2748511768730` |
| `code/kaggle_runs/runner_export_ft.py` | `3f4c9551456252553182f9ab4576e502f969442c52223bf39710fa4c7fe012fe` |
| `code/kaggle_runs/runner_grid_v4.py` | `eee4aa02833b810c31299399c233914057097da18d6818f80da4b2c06f383921` |
| `code/kaggle_runs/runner_grid_v5.py` | `c9248ccfa94ea5a428461abd6fa68ffac8db96ea33c1f1d0c83aa3e538cc7cd4` |
| `code/kaggle_runs/runner_v1_batch5_pilot.py` | `5f81359356c008b9dd712b14899a1f21b33d2a892cfc756a822ae2f663fa8347` |
| `code/kaggle_runs/runner_v2_batch5_pilot.py` | `d5463d30becf0d5eba82a338552e82293aa0f8a1ce032784c5fe106f5517e69b` |
| `code/kaggle_runs/runner_v3_batch5_pilot.py` | `06704e43fa24a4b9f94658dd1b1855958a1c905ce64c93da642fef42768452a2` |
| `code/kaggle_runs/runner_v4_batch5_pilot.py` | `dee932173ee3605811e6c3a51fa1023b279e5f046f0bb2781d9749dca17af821` |
| `code/kaggle_runs/runner_v5check.py` | `edc64e037fbe9694e9bd970b0bc059a009b2157d00e7988542fba71a04e4f689` |
| `code/ollama/OLLAMA_MODELS.json` | `c2f79a58f5109a282d012f5bfdac0ab728c7bdec5f36d21bf8f903c62da5c925` |
| `code/ollama/OLLAMA_MODELS_SECONDARY.json` | `1dd575aff0f171781dbacb26bc0865a2e664faad6caaba28871dbf3390697249` |
| `code/ollama/batch5_smoke.py` | `077bd94ae237bbb954596cb2906de945d07ac31d8b8d83fe6d1bde5c01146ffd` |
| `code/ollama/campusfix-b5-b0-nosuffix.Modelfile` | `e82fe9c4b6b3337f26e1843707f7912c8045fc05b5c0c98f26646f0199f2b2af` |
| `code/ollama/campusfix-b5-b0.Modelfile` | `4fcb33df643378d3e7a4b6c61bac308769ad9095ba1c82961d3d2750d6216020` |
| `code/ollama/campusfix-b5-ft-nosuffix.Modelfile` | `d829f4c9a1cd557abe9d165ff24d28ea6a7c54acefdb85b8b4c34f7dc9c6d778` |
| `code/ollama/campusfix-b5-ft.Modelfile` | `5c0c5b09efe91467af0c66da468c3c8d16f78983bb682047bcb7deeea454aecf` |
| `code/ollama/qwen3_8b_library.Modelfile` | `f296db100dbeaee762ade617041a132ac984ac27b3c8de66fa3c9089e975d831` |
| `code/ollama/template_and_params.txt` | `0831ce5d0b7dd4b7dc2435b45cae4e5d1feef81244f36dc0f8d08cc09ecd2f39` |
| `code/ollama/template_and_params_no_suffix.txt` | `f15e400b3f196f1e60111084b2f50e0181f73f455bdd3ee09747efe4ce90325b` |
| `code/scoring/batch5_score.py` | `2414f5039ffb929850d0b5b39b41d7f8a68ff57e8106f9ac5dd26914015cdafe` |
| `code/scoring_secondary/batch5_score_secondary.py` | `fe92628c20c0ddd4178180dd0e1a326db5862e8645766b878d120424552b624f` |
| `design/BATCH5_DECISIONS.md` | `347245333fde7815d38416e207aca9386da5ac7c28fa25dc0d718de1a3013f32` |
| `design/BATCH5_FINETUNE_PREREGISTRATION_DRAFT.md` | `93b96fccbda9bb6bb2142d770f0abe1d5df6b7509a1524332ed220562b7bcc74` |
| `design/BATCH5_FREEZE_MANIFEST.json` | `8c8f34fc1cb8ad5f095b8125f3ac115a239fba39e2b3e75e9fbcddc3f85f33af` |
| `design/BATCH5_OWNER_APPROVAL.json` | `9c4d2929955072580ea3c6d19bdb3397fb282d6c470964de758079d3b1e36255` |
| `design/GENERATOR_OWNER_STEPS.md` | `32bd05450bb2b5dbd73cebce5668308a310eb853bd48443b26aeada39424214c` |
| `design/addenda/ADDENDUM_A10_2026-11-21_PILOT_ATTEMPT_3_OOM_AND_PROPOSED_V3.md` | `1fe7ca96c94612193e93dc0e7417e80b4fd3c7859e2484ecbdabe477a111cd24` |
| `design/addenda/ADDENDUM_A11_2026-11-21_V3_AND_FALLBACK_B_APPROVED.md` | `bc11448fc023df7aa31a08c2d998d13ac1528705936e26a3089b913cc401bce8` |
| `design/addenda/ADDENDUM_A12_2026-11-21_PILOT_ATTEMPT_4_BATCH32_AND_PROPOSED_V4.md` | `a6c1e81ff6e2d3b6c88cddb5f7aab633d04bd284efbf105e97c1d19acc672175` |
| `design/addenda/ADDENDUM_A13_2026-11-21_V4_APPROVED.md` | `e301aff7ca13511340d4173b7c14e04f3ed6528a6cf1d3aa262e5333fac07dea` |
| `design/addenda/ADDENDUM_A14_2026-11-21_PILOT_PASSED_VERSIONS_PINNED.md` | `cfe3e4d405fafc9662ec935f62c05b24505e648cc8dbf59fe0000e735da3cfc4` |
| `design/addenda/ADDENDUM_A15_2026-11-21_GRID_APPROVED.md` | `87576fec808cbe0b02de5a4b69280270d6f1da4c1d1d3fbfd65f0e3ce9570aa0` |
| `design/addenda/ADDENDUM_A16_2026-11-21_GRID_ATTEMPT_1_AND_PROPOSED_V5.md` | `b181fb4a063989a683276619ce6b32c8d90f15772343efe8b4900a0d7d816924` |
| `design/addenda/ADDENDUM_A17_2026-11-21_OVERNIGHT_EXPORT_CODE_AND_PINS.md` | `3e0c5e5a1b0335a02c71fbfc0b34f861f112c93e91c95884cf91dda026681f1e` |
| `design/addenda/ADDENDUM_A18_2026-11-21_SCORING_WRAPPER_HASHED.md` | `b40be1295f50ddb49e04c0f8f35b067d456fe429850750a030b8d97a3115f184` |
| `design/addenda/ADDENDUM_A19_2026-11-21_B0_EXPORT_DONE_DOWNLOAD_STOPPED.md` | `ccee0b78e8c1c3472b16d9090459c86b36ea52f5b2ba039eced50b23b747a173` |
| `design/addenda/ADDENDUM_A1_2026-11-21_GENERATED_DATA_AND_CHECK_CODE.md` | `4e5a4467bc20ede30333b8c263647d86873b0cdbd4c339c78fb5c7d093858590` |
| `design/addenda/ADDENDUM_A20_2026-11-22_V5_APPROVED_GPU_CHECK_AND_NO_THINK_DECISION.md` | `6f81ea621e57d440f200219037a2fd1dafd29dfedf22ac8f6188bb5896d5fdc9` |
| `design/addenda/ADDENDUM_A21_2026-11-22_B0_DOWNLOAD_STOPPED_RAM.md` | `03eab6c11c731d7d307d748dc40282ed70180341ff0da2aa372dfa8cc6fa5523` |
| `design/addenda/ADDENDUM_A22_2026-11-22_V5_CHECK_PASSED_GRID_LAUNCHED.md` | `19a6755b7a3c2b26e3909db7744ec415848a8d24cc83463e3d432ebc1ea03058` |
| `design/addenda/ADDENDUM_A23_2026-11-22_GRID_SELECTED_B0_MODEL_FT_EXPORT.md` | `c6f3bcd005dc37f9cc01d6016bfa5d18691583fed8141a9be1f47d41d2a78970` |
| `design/addenda/ADDENDUM_A24_2026-11-22_B0_SMOKE_FT_EXPORT_AND_DOWNLOAD.md` | `bc2518ddee0a5358c0f5707b285076cbb9b1f42d74ee6ede1fd33d00d6e17231` |
| `design/addenda/ADDENDUM_A25_2026-11-22_FT_MODEL_PINNED.md` | `f774f3f3eb12a3a1a5acc1f5034786ddf327453b345ce4d164e6d720833b88e1` |
| `design/addenda/ADDENDUM_A26_2026-11-22_FT_SMOKE_PASSED_READY_FOR_GO.md` | `64ab12829e293b93c3e46ad6c5214190a2fda5faf1fdac877c522b5e5f9d0fb6` |
| `design/addenda/ADDENDUM_A27_2026-11-22_OWNER_GO_SCORING.md` | `1f2983d5368daaacc80e7dbe99f0d2b7b4fe6d3ea1bbff88509f50b2f04cedc4` |
| `design/addenda/ADDENDUM_A28_2026-11-22_SCORING_ATTEMPT1_WRONG_INTERPRETER.md` | `5d90a4551984a3f66f7effc8c5ccafcf4f35a38959019ba740a384c285d82c5d` |
| `design/addenda/ADDENDUM_A29_2026-11-22_PRIMARY_SCORING_RESULT.md` | `a9580349a7a8cdc20e7d12c73ef6cc8c0a2d79fed997d4679a7ccc36068038a7` |
| `design/addenda/ADDENDUM_A2_2026-11-21_CHECK_FILTER_SPLIT_SAMPLE_RESULTS.md` | `c52d7acc093925ec19e8a093a1e26de999e032a2f5ffcb0919885f38a7199591` |
| `design/addenda/ADDENDUM_A30_2026-11-22_SECONDARY_TEMPLATE_HASHED.md` | `2eacfbcb323f64e5c43b321ed7d2beafb79fd1aca65428a054d891ee2bbd2a44` |
| `design/addenda/ADDENDUM_A31_2026-11-22_SECONDARY_MODELS_PINNED.md` | `9c12a4333ca8bfa586e8f96e478e37b4c0742126783ad28ff98286426ba6a872` |
| `design/addenda/ADDENDUM_A32_2026-11-22_SECONDARY_RESULT_DESCRIPTIVE.md` | `3528495db98b3d833854a53a2da7477ed0c74a476d5f9311f979d88e527f1952` |
| `design/addenda/ADDENDUM_A3_2026-11-21_GENERATOR_MODEL.md` | `cb9e5165e71cbd182a82aaaf62b6b45600ec9f048c5537840946c192c67b327a` |
| `design/addenda/ADDENDUM_A4_2026-11-21_D8_REVIEW_AND_TRAINING_CODE.md` | `723ee30686e45036ae4fcf25dea139e1096af78e5414095098f1ed26e5bcf174` |
| `design/addenda/ADDENDUM_A5_2026-11-21_KAGGLE_DATASET_BUILT.md` | `c183a82f788db5ac8ab9d33e02a16f2080a2f5ac620ac7a05986e694201b1189` |
| `design/addenda/ADDENDUM_A6_2026-11-21_TRAINER_DEVIATION_APPROVED.md` | `58bd86e6a1d812aab8942db0deeee19168df8b91802bb667d0398308d7f8bb49` |
| `design/addenda/ADDENDUM_A7_2026-11-21_PILOT_ATTEMPT_1_NO_INTERNET.md` | `17805216cbad53e052ebaf8039026ed1a4a95cc98ed33788534d92eca77b41af` |
| `design/addenda/ADDENDUM_A8_2026-11-21_PILOT_ATTEMPT_2_AND_FIX.md` | `f18d237e6c5a645fbf151aa4c2e3431df2c91a3e61d51b887f646dde07541041` |
| `design/addenda/ADDENDUM_A9_2026-11-21_V2_APPROVED.md` | `715a608387223d96ff547cfa942bc9410420a46b848d3140f462d6b839fbc389` |
| `design/generator_package/ISSUE_TYPES.md` | `04503690470941c7b9c8c7cfddd708468961c8b2d1e44b9b1e08f75d3533c1d4` |
| `design/generator_package/OUTPUT_FORMAT.md` | `dc0f1bc3d2d051fc1069e0d0206ae84d8b1b8b42fc95ed95def96fef01ab56ae` |
| `design/generator_package/PROMPT_TO_PASTE.md` | `92015f39e316ca74e2e3f7a4a14faf5a97f4aca070b9510f3d2b3d5f513a6e4d` |
| `design/generator_package/RUBRIC.md` | `7b81efa7c4b7d2a84ee72d509aff05e30ee409014d170afa3a644f8606933455` |
| `design/generator_package_MANIFEST.json` | `5518ed669bda9f9f89437bf8092945ff304b63b23efe3a4f101996af02b75af5` |
| `results/checks/PILOT_REPORT.json` | `6148bf44f4e9ed4019929da8a1665d902e96a022c134150a1f5f05c55d7f0b57` |
| `results/checks/SMOKE_campusfix-b5-b0.json` | `b48a3483e12fad351110e88475eca1584dcc51c444772cd84ad7111e1320922f` |
| `results/checks/SMOKE_campusfix-b5-ft.json` | `81240c9fb244e33ab48b1f2b8d6d4d9335d94a0cf31fb475da1e224247885441` |
| `results/checks/V5CHECK_REPORT.json` | `8313a44368d1d6d3b95d223972d730dc5aceb306a322e86b4a2893a44f616dd2` |
| `results/export/EXPORT_RECORD_b0.json` | `7b5924cbd0a768c1800b07faaaecadb1214762823e3eb5f696418ceb2eadd075` |
| `results/export/EXPORT_RECORD_ft.json` | `23ada5f5200cf53750e30f1b8d8a52d9c980a9e1b687108a79f87fcdeecd7298` |
| `results/grid/SELECTION.json` | `f89573df0db012613014034bc9d9c1e76de7b312e3328cacf6e09bfca9556eae` |
| `results/grid/result_lr0.0001_ep2.json` | `30a0f832128aaa68e797f17be0c54af647d8f06f4f1981ef9df4934a1c2402eb` |
| `results/grid/result_lr0.0001_ep3.json` | `320b8163c0e65281c09db7fb85073c6a994e9da44de8dca062255308d2f29b07` |
| `results/grid/result_lr0.0002_ep2.json` | `1c57c94bc312a1471fbcf542b6d94df96a4d3ecb26404af94e774636de3e2d22` |
| `results/grid/result_lr0.0002_ep3.json` | `4b0f331d82f0e2ce5a51f9e1b561fc7dde6ca424344cd7d535fe0d895a3536c8` |
| `results/primary/GO_OWNER.json` | `95123fe58dad0ee61a232d4d26c30bf4d4ab85bc5191b357a5f207062cfb13ec` |
| `results/primary/REPORT_batch5.md` | `36aeb5554d9d77f85cb6a7eeccff07dd4d0a4410136ee35a1110781212424720` |
| `results/primary/report_batch5.json` | `a5fa2baade4814223d81e3cc00de76d2d6621ae4b42245bf9bca2965e78695a0` |
| `results/secondary/GO_OWNER.json` | `e6bde43c935e355af4f0da6806fffb7e879612a687d389deee4bbc392b581b8f` |
| `results/secondary/report_batch5_secondary.json` | `c1bbe6007796a73758612ef4f420773c4cd8b0fc8f68255da5add16c07abcb22` |
