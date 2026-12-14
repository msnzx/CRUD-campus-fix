"""Re-run only the local classify() step on the descriptions in results/chain.csv.

No vision call: the description column is reused as-is. Same stand-in, same routing rule
(photo_to_ticket.local_step), only OLLAMA_MODEL differs. Writes <out>/chain.csv.
Usage (from the repository root):
    python eval/vision/reclassify_descriptions.py eval/vision deepseek-r1:8b eval/vision/results_deepseek
"""
import csv
import os
import sys
from pathlib import Path

vision_dir, model, out_dir = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
os.environ["OLLAMA_MODEL"] = model  # set before photo_to_ticket imports the app config
sys.path.insert(0, str(vision_dir))
import catalog  # noqa: E402
import photo_to_ticket as p  # noqa: E402

src = vision_dir / "results" / "chain.csv"
out_csv = out_dir / "chain.csv"
if out_csv.exists():
    raise SystemExit(f"{out_csv} already exists; not overwriting.")
out_dir.mkdir(parents=True, exist_ok=True)

seed = catalog.seed_rows()
admin, cfg = p.SeedStandIn(seed), p.settings()
assert cfg.ollama_model == model, cfg.ollama_model
names = {"issue_types": {r["issue_type_id"]: r["name"] for r in seed["issue_types"]},
         "priorities": {r["priority_id"]: r["name"] for r in seed["priorities"]},
         "departments": {r["department_id"]: r["name"] for r in seed["departments"]}}

with src.open(encoding="utf-8", newline="") as f:
    source = list(csv.DictReader(f))

rows = []
for i, s in enumerate(source, start=1):
    vision_ok = s["vision_seconds"] != p.FAILED
    local = p.local_step(s["description"] if vision_ok else "", admin, cfg, names)
    row = {"filename": s["filename"], "description": s["description"],
           **{k: local[k] for k in ("issue_type", "priority", "department", "ai_routing_status")},
           "vision_seconds": s["vision_seconds"] + " (reused)",
           "local_seconds": f"{local['local_seconds']:.3f}",
           "total_seconds": "",
           "models": f"vision=claude-sonnet-5-5 (reused from results/chain.csv); local={model}; "
                     f"classifier_confidence={local['confidence']}"}
    rows.append(row)
    print(f"[{i}/{len(source)}] {s['filename']}: {row['issue_type']} / {row['priority']} / {row['ai_routing_status']}"
          + (f"  ({local['error']})" if local["error"] else ""))
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=p.FIELDS)
        w.writeheader()
        w.writerows(rows)
print(f"\n{len(rows)} rows -> {out_csv}")
