Paste everything below the line as your first message, with RUBRIC.md, ISSUE_TYPES.md and OUTPUT_FORMAT.md attached.

---

I need **300 synthetic campus maintenance and service tickets** to train a ticket classifier. They are fictional: written as if by students, faculty and staff at a university, reporting problems through a campus help form.

**Attached:**
- `RUBRIC.md`: how to decide priority;
- `ISSUE_TYPES.md`: the allowed issue types and departments;
- `OUTPUT_FORMAT.md`: the exact output format, batch sizes and counts.

Follow them exactly.

**How to work:**
1. **Label first.** For each ticket, first choose the issue type and the priority, then write a ticket whose facts justify exactly that priority under `RUBRIC.md`.
2. **Exact counts:** 102 URGENT, 66 HIGH, 66 MEDIUM, 66 LOW. Every batch of 50 has 17 URGENT, 11 HIGH, 11 MEDIUM and 11 LOW.
3. **Cover all 32 issue types** across the set, each at least 3 times.
4. **URGENT tickets** must cover many different dangers, not mostly fire. For example: smoke or sparks, gas smell, chemical spill or odor, live wires, a person trapped in an elevator, uncontrolled flooding, no heat in freezing weather in a residence hall, a threat or weapon, an intruder, a hazard people are walking into, a medical risk from a building failure.
5. **Include boundary cases on both sides of each rule.** Use the rubric's rules on flooding, other property damage, lockouts, elevators, smoke and sparks, outages, recurrence, workarounds, and past or contained hazards. For example, include both a contained leak and an uncontrolled flood, and both an ordinary lockout and a lockout with real danger.
6. **Vary the writing naturally:**
   - length, from one line to a short paragraph;
   - tone (calm, annoyed, worried, polite, terse);
   - the writer (student, faculty, staff, visitor);
   - formality, with occasional typos or missing punctuation.
   - Tone must never decide the label: the facts decide.
7. **No personal data:** no real names, emails, phone numbers or ID numbers. Use invented, generic place names.
8. Each ticket describes one problem. The text never states its own label.

**Start with batch 1 (G-001 to G-050)** as one JSON Lines code block, then a one-line count. When I say "next", continue with the next batch. Do not ask me questions; decide from the rubric. If a rule is ambiguous, follow its wording and explain in `label_reason`.
