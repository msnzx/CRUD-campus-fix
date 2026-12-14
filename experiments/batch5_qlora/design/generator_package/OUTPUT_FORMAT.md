# Output format

Return **JSON Lines**: one JSON object per line, inside a single code block per batch, with no other text inside the block.

```
{"ticket_id": "G-001", "issue_type": "Plumbing", "department": "Facilities", "priority": "MEDIUM", "text": "The sink in the 2nd floor kitchenette drains really slowly, takes like 5 min to empty. Not urgent, just annoying.", "label_reason": "Functional problem that can wait, no safety risk (MEDIUM)."}
```

| Field | Rule |
|---|---|
| `ticket_id` | `G-001` to `G-300`, in order, no gaps |
| `issue_type` | Exactly one name from `ISSUE_TYPES.md` |
| `department` | The department for that issue type, or Residence Life for a residence lockout |
| `priority` | `LOW`, `MEDIUM`, `HIGH` or `URGENT`, decided from the facts under `RUBRIC.md` |
| `text` | The ticket as the requester would type it: 1 to 6 sentences, at most 120 words |
| `label_reason` | One short sentence naming the rubric rule that decides the priority |

## Batches

- Produce **6 batches of 50 tickets** (G-001–G-050, G-051–G-100, and so on).
- **Every batch contains exactly 17 URGENT, 11 HIGH, 11 MEDIUM and 11 LOW.**
- **Totals: 102 URGENT, 66 HIGH, 66 MEDIUM, 66 LOW = 300.**
- After each batch, outside the code block, give one line: the count per priority in that batch.

## Hard rules

- **No personal data.**
  - No real person's name, email, phone number, student ID or room-specific personal detail.
  - Use generic invented places, for example "the 3rd floor lounge in North Hall" or "Lab 214".
- **The label comes first.** Decide the issue type and priority, then write a ticket whose **facts** support exactly that priority.
- **The text never states the label.** It must not say "this is URGENT priority" or name the category in label form. A requester may use ordinary words like "urgent" or "asap" casually, but the facts decide.
- **Each ticket is about one problem.**
