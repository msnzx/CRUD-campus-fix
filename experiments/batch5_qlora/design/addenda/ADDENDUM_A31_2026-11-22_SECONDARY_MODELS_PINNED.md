# Batch 5 addendum A31 (2026-11-22, 21:27 ET): secondary no-suffix models created and pinned

This file is an addition to freeze batch5-v1. No hashed file was changed. It was written **before** any secondary test-set call. Descriptive only.

## Models (Ollama 0.40.8)

| Arm | Model | Digest |
|---|---|---|
| B0 | `campusfix-b5-b0-nosuffix` | `0d9cf01a932c5ee3287ba84971d6027d112b7a70ee95a81ad4911c969a160a0f` |
| FT | `campusfix-b5-ft-nosuffix` | `43a628612dd39b4754423b98e6563dc1e6216767827ad5c4b81441fd2d454e5e` |

**Pinned** in `ollama/OLLAMA_MODELS_SECONDARY.json`, sha256 `1dd575aff0f171781dbacb26bc0865a2e664faad6caaba28871dbf3390697249`.

## Template checks

- For both models, the `ollama show --modelfile` TEMPLATE and PARAMETER section matches `template_and_params_no_suffix.txt` (`f15e400b…`, A30).
- That section is **byte-identical** between the two models, and "/no_think" does not appear in it.

## Primary models unchanged

The primary models and `OLLAMA_MODELS.json` are unchanged: `facf5527…` and `d98f8ea8…`.
