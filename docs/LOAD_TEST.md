# Load test: 30 tickets through the AI worker

> This was a one-off rehearsal for the demo. It ran against the team's shared Supabase **test** project, with the owner's approval, on 2026-11-30. It used the deploy-branch backend with no app code changed. The script is `eval/load/load_test.py`.

## What was tested

- **Load:** 5 test accounts (`loadtest-01..05@caldwell.edu`) submitted 30 tickets within about 10 seconds. They used the same insert the web form uses, and every title started with `[LOADTEST]`.
- **Backend:** the app's own backend (`uvicorn app.main:app`) classified them with `qwen3:8b` on a local Ollama.
- **No email:** SMTP was forced off for the run, so no email was sent.

## Results

| Measure | Result |
|---|---|
| Tickets created | 30 of 30 in 9.9 s, 0 errors |
| Time from creation to routing (`ai_routing_status` set) | median 165 s, slowest 318 s |
| Queue drained | 5.3 min after the first ticket |
| Worker throughput | about one ticket per 10 s |
| Final routing | all 30 AUTO_ROUTED |
| Worker or Ollama errors in the backend log | 0 |

**What this means:**
- **The bottleneck is the single local model, not the database.** A ticket submitted behind 29 others waits about 5 minutes to be routed.
- **Accuracy was not scored.** The tickets were near-identical projector reports, so "all auto-routed" says nothing about routing quality.

## Cleanup

- **The first cleanup pass missed 29 of 30 tickets.** It matched on `title`, but the app's AI enrichment had already rewritten those titles. A follow-up matched on `original_title` and soft-deleted the other 29, so all 30 are now deleted (`deleted_at` set). The script now matches on `original_title`.
- **The 5 `loadtest-NN` accounts still exist** in the test project.
- **Their 30 notifications were marked not-to-send.** They were set to `delivery_status = FAILED`, `attempts = 5`, with the error message "Not sent: load-test notification, cancelled by owner 2026-11-30". They were not deleted, and no other row was touched.

## Limits

- **It was one run**, on one machine, with one model.
- **The tickets were all alike**, so this measures throughput, not classification.
- **It does not compare models or workers.** Which worker classified each ticket is not recorded by this backend.

## Reproduce

From the repository root, with `backend/.env` and the backend's requirements:

```
python eval/load/load_test.py --dry-run   # plan, target and read-only checks, no writes
python eval/load/load_test.py             # the real run (writes to the target project)
```

Only run it against a test project you are approved to write to.

The following are gitignored and stay out of git:
- the results (`eval/load/results/`: ticket ids, accounts, backend log);
- `backend/.env`;
- the `.venv`.
