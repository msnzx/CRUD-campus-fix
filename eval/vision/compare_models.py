"""Side-by-side: qwen3:8b (results/chain.csv) vs deepseek-r1:8b (results_deepseek/chain.csv).

Usage (from the repository root): python eval/vision/compare_models.py eval/vision
"""
import csv
import statistics
import sys
from collections import Counter
from pathlib import Path

v = Path(sys.argv[1])
load = lambda p: {r["filename"]: r for r in csv.DictReader(p.open(encoding="utf-8", newline=""))}
q, d = load(v / "results" / "chain.csv"), load(v / "results_deepseek" / "chain.csv")
assert q.keys() == d.keys(), "photo lists differ"
LEVEL = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "URGENT": 4}


def table(title, key, order=None):
    cq, cd = Counter(r[key] for r in q.values()), Counter(r[key] for r in d.values())
    keys = order or sorted(set(cq) | set(cd), key=lambda k: -(cq[k] + cd[k]))
    print(f"\n{title:<24}{'qwen3:8b':>10}{'deepseek-r1:8b':>16}")
    for k in keys:
        print(f"  {k:<22}{cq[k]:>10}{cd[k]:>16}")


table("Priority", "priority", ["URGENT", "HIGH", "MEDIUM", "LOW", "NEEDS_REVIEW", "FAILED"])
table("Department", "department")
table("Routing status", "ai_routing_status", ["AUTO_ROUTED", "NEEDS_REVIEW", "FAILED"])
for name, rows in (("qwen3:8b", q), ("deepseek-r1:8b", d)):
    s = [float(r["local_seconds"]) for r in rows.values()]
    print(f"  local seconds {name:<15} median {statistics.median(s):.1f}, max {max(s):.1f}, total {sum(s):.0f}")


def gap(f):
    a, b = q[f], d[f]
    pa, pb = LEVEL.get(a["priority"]), LEVEL.get(b["priority"])
    prio = abs(pa - pb) if pa and pb else (0 if a["priority"] == b["priority"] else 3)
    return 2 * (a["issue_type"] != b["issue_type"]) + 2 * (a["department"] != b["department"]) + prio


same_type = sum(q[f]["issue_type"] == d[f]["issue_type"] for f in q)
same_prio = sum(q[f]["priority"] == d[f]["priority"] for f in q)
same_dept = sum(q[f]["department"] == d[f]["department"] for f in q)
print(f"\nAgreement on {len(q)} photos: issue type {same_type}, priority {same_prio}, department {same_dept}")
print("\nTop 8 disagreements (score = 2 x type differs + 2 x department differs + priority levels apart)")
for f in sorted(q, key=lambda f: (-gap(f), f))[:8]:
    a, b = q[f], d[f]
    print(f"  [{gap(f)}] {f}\n      qwen3   : {a['issue_type']} / {a['priority']} / {a['department']}"
          f"\n      deepseek: {b['issue_type']} / {b['priority']} / {b['department']}")
