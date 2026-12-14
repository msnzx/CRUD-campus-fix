# Batch 5 generator: owner steps (owner only, do NOT give this file to ChatGPT)

The package is `generator_package/`. Give ChatGPT **only** the three attachments and the prompt text below. Nothing else from this folder, the repo or `.campusfix-private` goes into the chat.

## Before you start

**The design is frozen as batch5-v1** (`BATCH5_FREEZE_MANIFEST.json`). Generation may start.

**Before you start, check the package is unchanged:** each file's hash must equal the value in the manifest.

## Steps

1. **Use an isolated chat.** Open a **new ChatGPT chat with memory off** (a Temporary Chat if available), **not inside a Project**, with no custom instructions that mention CampusFix.
2. **Record the model** name and version shown in ChatGPT (for example the model picker label) and the date. This becomes the generator record (design D6).
3. **Attach** `RUBRIC.md`, `ISSUE_TYPES.md` and `OUTPUT_FORMAT.md`.
4. **Paste** the text of `PROMPT_TO_PASTE.md` **below its line** as the first message.
5. **Say "next"** after each batch until G-300.
   - If ChatGPT asks anything, answer only "Decide from the rubric and explain in label_reason."
   - Do not correct, steer or comment on tickets.
6. **Save each code block unchanged** as `chatgpt_batch1.jsonl` … `chatgpt_batch6.jsonl`. Export or save the transcript if you can.
7. **Bring back** the six files and the model record. The assistant then:
   - checks the counts and schema mechanically, without editing any text;
   - runs the overlap filter against the evaluation data;
   - draws the D8 sample of 60 with seed 20261121, for your review.

## The package files (sha256)

The hashes of all four files are in `generator_package_MANIFEST.json`. They are checked before and after.
