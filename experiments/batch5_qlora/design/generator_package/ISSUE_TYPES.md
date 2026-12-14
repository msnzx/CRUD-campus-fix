# Issue types, departments and label values

Use these names exactly as written (case, spaces and slashes included).

## Issue types (32) and their department

| Issue type | Department | Description |
|---|---|---|
| Elevator | Facilities | Elevator faults or outages |
| Pest Control | Facilities | Insects, rodents, infestations |
| Cleaning / Custodial | Facilities | Spills, trash, sanitation |
| Structural | Facilities | Ceilings, floors, walls, stairs |
| Window | Facilities | Broken, stuck, or leaking windows |
| Door / Lock | Facilities | Doors, locks, access hardware |
| Furniture | Facilities | Broken or missing desks, chairs, fixtures |
| Lighting | Facilities | Burnt-out or flickering lights |
| Heating / Cooling | Facilities | HVAC, temperature, ventilation |
| Electrical | Facilities | Outlets, wiring, power loss |
| Plumbing | Facilities | Leaks, clogs, water damage, fixtures |
| Printing | IT | Printers, copiers, print quotas |
| Software | IT | Applications and licensing |
| Account / Login | IT | Passwords, access, authentication |
| Computer / Hardware | IT | Desktops, laptops, peripherals |
| Classroom Technology | IT | Projectors, displays, podium equipment |
| Wi-Fi / Network | IT | Connectivity and network access |
| Laundry | Residence Life | Washers and dryers |
| Housing / Roommate | Residence Life | Room assignments and housing concerns |
| Residence Maintenance | Residence Life | Residence hall repairs and upkeep |
| Club / Organization | Student Engagement | Student organization requests |
| Event Support | Student Engagement | Setup and support for campus events |
| Security Concern | Campus Safety | Non-emergency security matters |
| Lost and Found | Campus Safety | Lost or recovered property |
| Safety Hazard | Campus Safety | Unsafe conditions requiring attention |
| ID Card | Campus Safety | Campus ID issuance and access |
| Parking | Campus Safety | Parking permits, spaces, violations |
| Vending | IT | Vending machines **(documented exception: Vending goes to IT)** |
| Meal Plan | Dining | Meal plan and swipe issues |
| Dining Service | Dining | Food quality, service, dining facilities |
| Financial Aid | Finance | Aid, scholarships, disbursement |
| Billing | Finance | Tuition, fees, payments |

**Department exception:** a residence lockout (issue type `Door / Lock`) goes to **Residence Life**.

**`Other` is not used.** Every ticket must have exactly one clear issue type from this table.

## Label values

- `priority`: `LOW`, `MEDIUM`, `HIGH` or `URGENT`, as defined in `RUBRIC.md`.
- `department`: the department shown for the issue type above, or Residence Life for a residence lockout.
