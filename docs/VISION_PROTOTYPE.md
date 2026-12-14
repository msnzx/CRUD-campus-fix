# Vision prototype: photo → ticket

> **Prototype, not in the app.** This is an offline evaluation script under `eval/vision/`. Nothing in `backend/`, `frontend/` or `supabase/` was changed. The app lets people attach photos, but no AI reads them, and nothing here runs in production.

## Question

Can a ticket be created from a photo alone? A vision model describes the problem, then the app's existing local classifier routes it.

## How it works

`eval/vision/photo_to_ticket.py` processes each photo in two steps.

1. **Vision (Claude, `claude-sonnet-5-5`).**
   - **Input:** the image plus one fixed instruction. No file name, label, caption or category list is sent.
   - **Image prep:** each image is resized to at most 1568 px and re-encoded as JPEG, which drops its metadata.
   - **Instruction:** "This photo was submitted with a campus maintenance or IT report. In 2 to 4 sentences, say what is visibly wrong, including any text on screens or signs. If nothing looks wrong, say so. Do not describe people or faces."
2. **Local classification.**
   - **Input:** the description becomes the ticket text.
   - **Classifier:** `backend/app/classify.py:classify()`, unchanged, running on Ollama.
   - **Database:** a read-only stand-in answers the classifier's reads from the seed migrations. No connection is made and no keys are used.
   - **Routing:** `ai_routing_status` comes from a copy of the rule in `backend/app/main.py` (`_process_classification`).

A failed step is recorded as FAILED, never skipped.

## Results (34 photos, 2026-12-06/07)

| Measure | Result |
|---|---|
| Photos turned into tickets | 34 of 34, with no file names or hints |
| Time per photo, end to end | about 5.5 s (median: vision 2.9 s + local qwen3:8b 2.6 s) |
| Vision step alone (separate timing run) | median 1.92 s, 90th percentile 2.67 s, slowest 4.99 s |
| Descriptions matched the real problem | 31 of 34 (1 partly, 2 could not be graded) |
| Final routing (issue type, priority, department) | **unscored** |

**About the description grade:**
- Descriptions were graded against the file names by Claude (the same model family that wrote them), and 9 details were then spot-checked by the project owner against the photos: 9 of 9 correct; one further detail was not checked.
- 31 matched, 1 partly, 2 could not be graded because the file name names no defect.
- The file names name the problem, for example "Leaking Washer in a Laundromat", and were never sent to the model.
- The grades are in [`eval/vision/vision_description_grading.csv`](../eval/vision/vision_description_grading.csv) (file names and grades only, no photos).

### Local model comparison

The same 34 descriptions were classified with two local models: the qwen3:8b run as reported, and deepseek-r1:8b, the app's configured default. No new vision calls were made for the second run.

| | qwen3:8b | deepseek-r1:8b |
|---|---|---|
| Priority URGENT / HIGH / MEDIUM / LOW | 2 / 25 / 6 / 1 | 12 / 11 / 10 / 0 |
| Sent to review (NEEDS_REVIEW) | 0 | 0 |
| Failed | 0 | 1 (182 s, just past the app's 180 s Ollama timeout) |
| Local step median / slowest | 2.6 s / 12.1 s | 16.0 s / 182.0 s |
| Agreement between models | issue type 21/34, priority 17/34, department 26/34 | |

**Observations (not scored):**
- **qwen3 over-assigns HIGH:** 25 of 34 photos got HIGH.
- **DeepSeek is about 6× slower**, and it escalates hazards to URGENT and Campus Safety. Examples are the cracked tile, the dangling smoke detector and the tilted vent.
- **Neither model sent anything to review.** In the app, every one of these tickets would have been auto-routed. The classifier reports a fixed confidence of 1.0 for any non-review answer, so the 0.75 threshold never sends a ticket to review.

## Limits

- **This is a prototype.** It is not in the app, has no upload UI and has not been tested on a running backend.
- **The routing accuracy is unknown.** Draft labels exist but are unreviewed, and the final answers have not been scored.
- **The sample is small:** 34 photos from the course's shared incident-photo folder, not tickets submitted through the app. A set of phone photos has not been run yet.
- **The grading is weak evidence.** The grader was the same model family that wrote the descriptions, the reference was the file name, and only 9 details were checked by a person.
- **Two of the screen photos were digitally edited.**
- **The images go to an external API.** Using this for real would send campus photos to Anthropic. The instruction asks the model not to describe people, but nothing in the code blurs faces.

## Reproduce

From the repository root, with `ANTHROPIC_API_KEY` in `.env` and Ollama running:

```
pip install -r eval/vision/requirements.txt
python eval/vision/photo_to_ticket.py --dry-run     # checks only, no model calls
python eval/vision/photo_to_ticket.py               # writes eval/vision/results/chain.csv
python eval/vision/describe_only.py --timing        # vision-step timing run
python eval/vision/reclassify_descriptions.py eval/vision deepseek-r1:8b eval/vision/results_deepseek
python eval/vision/compare_models.py eval/vision   # qwen3 vs deepseek side by side
```

`reclassify_descriptions.py` re-runs only the local step on the descriptions in `results/chain.csv`, so it makes no vision calls.

- **Gitignored:** photos, results and labels are kept out of git.
- **Choosing the local model:** set it with `OLLAMA_MODEL`. The default for the comparison run was qwen3:8b.
- **The full run costs about $0.20** for the vision calls. The local step is free.
