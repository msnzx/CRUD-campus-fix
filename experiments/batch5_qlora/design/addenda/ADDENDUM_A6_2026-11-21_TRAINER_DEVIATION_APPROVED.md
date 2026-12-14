# Batch 5 addendum A6 (2026-11-21): owner approves the trainer deviation

This file is an addition to freeze batch5-v1. No hashed file was changed; the freeze and addenda A1–A5 are unchanged.

## Approval

**Owner statement, quoted:** "I approve the deviation: Hugging Face Trainer with an explicit answer-only loss mask instead of TRL SFTTrainer."

- **Approved by:** Akaki Jvarsheishvili (owner), 2026-11-21.
- **Deviation approved:** the one declared in addendum A4, section 3.
- **Code it covers:** `kaggle/batch5_train.py`, sha256 `eaf76c5e98f2fcba01ac32495ee1045fec1a25a787cf272b4309f9aa8fc62566`, unchanged since A4.

**What this changes.**
- The training loop uses `transformers.Trainer` with an explicit loss mask: loss on the assistant answer plus `<|im_end|>` only.
- TRL is not used and does not need to be installed.
- No frozen hyperparameter, data file, seed, selection rule or test rule changes.

## Pilot environment (recommendation, recorded for the pinning addendum)

- **GPU:** Kaggle "GPU T4 x2". The script uses one GPU.
  - The T4 supports bitsandbytes 4-bit but not bf16, so the compute dtype will be fp16. The pilot records this.
  - The P100 is not recommended: current bitsandbytes builds give limited support to its older architecture.
- **Install:** `pip install -q -U "transformers>=4.51" peft bitsandbytes accelerate datasets huggingface_hub`
  - This keeps Kaggle's preinstalled torch.
  - Qwen3 needs transformers 4.51 or later.
- **The exact versions** that get installed are recorded by the pilot, then pinned before the grid runs.
