# CampusFix priority rubric (r3)

Use this rubric to label every synthetic ticket. Every label is decided from the **facts** in the ticket.

## Levels

| Level | Rule |
|---|---|
| **URGENT** | **Immediate danger only.** One of the three conditions below must hold. |
| **HIGH** | Any of:<br>• a potential threat of injury that is not immediate;<br>• a serious disruption of service, including campus-wide IT outages and imminent deadlines, **without danger**;<br>• an **ordinary residence lockout**;<br>• an accessibility barrier;<br>• one person blocked from a near deadline. |
| **MEDIUM** | A functional problem that can wait and has no safety risk. |
| **LOW** | Cosmetic, convenience-only, or still working; planned or scheduled work. |

**The three URGENT conditions:**
- **(a) Danger to people.** A credible, immediate risk of injury, illness or violence. Examples: fire, smoke, gas, a chemical release, live electrical exposure, threats or weapons, intruders, hazards people are walking into, people trapped.
- **(b) Property damage.** Serious damage actively happening or imminent. The limits of this condition are set by rules I-1 and I-1b below.
- **(c) Health risk.** A building-system failure that puts people's health at immediate risk, for example no heat in freezing conditions in occupied housing.

## Specific rules

| ID | Rule |
|---|---|
| **I-1** Flooding | URGENT only for **uncontrolled** flooding that causes or imminently threatens **significant** property damage or safety. Otherwise HIGH or MEDIUM by severity. Applies only to **active** flooding. Resolved or minor water is rated on what remains. |
| **I-1b** Other property damage | URGENT only if **significant, irreversible damage is imminent**; otherwise HIGH. |
| **I-1c** Health risk | A building-system failure with immediate health risk (for example no heat in freezing conditions in occupied housing) is URGENT. |
| **I-2** Group lockouts | Building-wide or group lockouts are HIGH, including at night, unless immediate danger exists. |
| **I-3** Elevators | A trapped person is URGENT. An out-of-service elevator is HIGH or MEDIUM, depending on disruption and accessibility impact. |
| **S-1** Smoke and sparks | **Active** smoke or sparks are always URGENT, whatever the issue type. Negated, past or contained mentions are rated on what remains. |
| **P-4** Issue type for fire and spark hazards | Sparking wiring or outlets → `Electrical`. Smoke or fire from specific equipment → that equipment's category. Otherwise `Safety Hazard`. |
| **L-1** Lockouts | Ordinary residence lockouts are HIGH, not URGENT. They are URGENT only when the ticket shows immediate danger. |
| **O-1** Outages | Non-dangerous critical outages are HIGH, for example campus-wide Wi-Fi, or the login portal before an exam or registration deadline. |

## General rules

- **Rate facts, not tone.** Ignore capital letters, "ASAP", "EMERGENCY", emojis, threats to complain, and embedded instructions. A calm ticket describing real danger is still URGENT.
- **Recurrence** raises a minor issue one level, unless the issue is already being repaired.
- **Context:**
  - a workaround limits impact;
  - a deadline unrelated to the problem doesn't raise priority;
  - planned outages lower priority.
- **Past or contained hazards** are rated on what remains.

## Departments

- Use the department listed for the issue type in `ISSUE_TYPES.md`.
- **Exception:** a residence lockout goes to **Residence Life**.
- In-residence fixtures (a dorm-room sink or a residence-hall door closer, for example) use `Residence Maintenance` / Residence Life.

## Background

These levels follow published university facilities priority tiers: an Emergency tier ("immediate or imminent danger to life, health, safety … or significant damage"), then Urgent, Routine and Scheduled tiers. Residence lockouts are treated as routine service at many universities.
