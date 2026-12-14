"""Photo -> ticket chain: Claude vision describes each photo, the app's own local classifier routes it.

Per photo:
  1. Vision: describe_only.describe() (same instruction, model and resize step; the image
     only, no file name or labels).
  2. Local: the description goes, as the ticket text, to backend/app/classify.py:classify()
     unchanged, with OLLAMA_MODEL (default qwen3:8b). Its database reads are answered by a
     read-only stand-in built from the seed migrations: no connection, no keys.
  3. ai_routing_status from a copy of the rule in backend/app/main.py (see routing_status()).

A failed step is recorded as FAILED, never skipped. If vision fails, the ticket still goes
on with no description, as an app ticket would, and the classifier decides what happens.

Usage (from the repository root):
    python eval/vision/photo_to_ticket.py --dry-run                     # checks only, no model calls
    python eval/vision/photo_to_ticket.py [--photos-dir DIR] [--labels eval/vision/labels.csv]

Writes <out-dir>/chain.csv (default eval/vision/results/) and the raw vision responses in
<out-dir>/raw_chain/. With --labels it also prints accuracy (type, priority, priority
within one level); NEEDS_REVIEW is counted as NEEDS_REVIEW, never as the MEDIUM placeholder.
"""
import argparse
import csv
import json
import os
import sys
import time
import urllib.request
from pathlib import Path
from types import SimpleNamespace

import catalog
from describe_only import IMAGE_TYPES, INSTRUCTION, MODEL as VISION_MODEL, describe
from run_eval import MAX_RETRIES, PHOTOS, RESULTS, api_key, image_block

sys.path.insert(0, str(catalog.REPO / "backend"))
os.environ.setdefault("OLLAMA_MODEL", "qwen3:8b")
from app.classify import classify  # noqa: E402  (the app's classifier, untouched)
from app.config import Settings    # noqa: E402

FAILED = "FAILED"
NEEDS_REVIEW = "NEEDS_REVIEW"
FIELDS = ["filename", "description", "issue_type", "priority", "department", "ai_routing_status",
          "vision_seconds", "local_seconds", "total_seconds", "models"]


class SeedStandIn:
    """Read-only stand-in for the Supabase admin client that classify() receives.

    It answers only table(...).select(...).eq(...).execute() from the seed rows. Anything
    else (insert, update, rpc, ...) does not exist here, so it can never write.
    """

    def __init__(self, rows: dict):
        self._rows = rows

    def table(self, name: str):
        return _Query(self._rows[name])


class _Query:
    def __init__(self, rows: list[dict]):
        self._rows, self._columns = rows, None

    def select(self, columns: str):
        self._columns = [c.strip() for c in columns.split(",")]
        return self

    def eq(self, column: str, value):
        self._rows = [r for r in self._rows if r.get(column) == value]
        return self

    def execute(self):
        return SimpleNamespace(data=[{c: r[c] for c in self._columns} for r in self._rows])


def routing_status(result, cfg: Settings) -> str:
    """ai_routing_status for one classify() result.

    Copied from backend/app/main.py, _process_classification() (deploy branch), without its
    database writes: no result -> FAILED; confident -> AUTO_ROUTED; otherwise NEEDS_REVIEW.
    """
    if result is None:
        return "FAILED"
    confident = (
        not result.needs_review
        and result.confidence > 0
        and result.confidence >= cfg.ai_confidence_threshold
        and result.department_id is not None
    )
    return "AUTO_ROUTED" if confident else "NEEDS_REVIEW"


def settings() -> Settings:
    # Placeholders only: the stand-in replaces the database, so no URL or key is ever used.
    return Settings(supabase_url="https://seed-stand-in.invalid", supabase_publishable_key="unused",
                    supabase_service_role_key="unused-seed-stand-in", smtp_host="")


def local_step(description: str, admin: SeedStandIn, cfg: Settings, names: dict) -> dict:
    """Description -> classify() -> names and routing status. Never raises."""
    start = time.perf_counter()
    try:
        result = classify({"ticket_id": None, "description": description}, admin, cfg)
        error = ""
    except Exception as exc:  # classify() catches its own errors; this is a second net
        result, error = None, f"{type(exc).__name__}: {exc}"
    seconds = time.perf_counter() - start
    status = routing_status(result, cfg)
    if result is None:
        return {"issue_type": FAILED, "priority": FAILED, "department": FAILED, "ai_routing_status": status,
                "local_seconds": seconds, "confidence": None, "error": error}
    return {"issue_type": names["issue_types"].get(result.issue_type_id, FAILED),
            # In review cases classify() returns MEDIUM only as a placeholder.
            "priority": NEEDS_REVIEW if result.needs_review else names["priorities"].get(result.priority_id, FAILED),
            "department": names["departments"].get(result.department_id, "none"),
            "ai_routing_status": status, "local_seconds": seconds, "confidence": result.confidence, "error": error}


def ollama_has(model: str) -> str:
    try:
        with urllib.request.urlopen("http://localhost:11434/api/tags", timeout=5) as r:
            installed = {m["name"] for m in json.load(r)["models"]}
        return "yes" if model in installed else f"NO (installed: {', '.join(sorted(installed))})"
    except Exception as exc:
        return f"NOT REACHABLE ({type(exc).__name__})"


def read_labels(path: Path, issue_types: list[str], priorities: list[str]) -> dict:
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = {r["filename"].strip(): r for r in csv.DictReader(f)}
    bad = [name for name, r in rows.items()
           if r["correct_issue_type"].strip() not in issue_types or r["correct_priority"].strip() not in priorities]
    if bad:
        raise SystemExit(f"{path.name}: {len(bad)} row(s) without an allowed issue type or priority, e.g. {bad[:3]}")
    return {name: (r["correct_issue_type"].strip(), r["correct_priority"].strip()) for name, r in rows.items()}


def score(rows: list[dict], labels: dict, levels: dict) -> None:
    scored = [r for r in rows if r["filename"] in labels]
    n = len(scored)
    if not n:
        print("\nNo photo in this run has a label; nothing scored.")
        return
    type_ok = sum(r["issue_type"] == labels[r["filename"]][0] for r in scored)
    prio_ok = sum(r["priority"] == labels[r["filename"]][1] for r in scored)
    near = sum(r["priority"] in levels and abs(levels[r["priority"]] - levels[labels[r["filename"]][1]]) <= 1
               for r in scored)
    pct = lambda k: f"{k}/{n} ({100 * k / n:.0f}%)"
    print(f"\nScored against labels ({n} photos; FAILED and NEEDS_REVIEW count as wrong):")
    print(f"  issue type correct        {pct(type_ok)}")
    print(f"  priority correct          {pct(prio_ok)}")
    print(f"  priority within one level {pct(near)}")
    print(f"  NEEDS_REVIEW priority     {sum(r['priority'] == NEEDS_REVIEW for r in scored)}")
    print(f"  FAILED                    {sum(r['ai_routing_status'] == FAILED for r in scored)}")
    print("  The labels were drafted with Claude's help and reviewed by one person.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--photos-dir", type=Path, default=PHOTOS)
    parser.add_argument("--out-dir", type=Path, default=RESULTS)
    parser.add_argument("--labels", type=Path, help="optional labels.csv for scoring")
    parser.add_argument("--dry-run", action="store_true", help="checks only; no vision or Ollama call")
    args = parser.parse_args()

    photos = sorted(p for p in args.photos_dir.glob("*") if p.suffix.lower() in IMAGE_TYPES)
    other = sorted(p.name for p in args.photos_dir.glob("*") if p.is_file() and p.suffix.lower() not in IMAGE_TYPES)
    if other:
        print(f"NOTE: {len(other)} file(s) skipped, not a supported image type: {', '.join(other)}")
    if not photos:
        raise SystemExit(f"No photos in {args.photos_dir}.")

    rows_seed = catalog.seed_rows()
    admin, cfg = SeedStandIn(rows_seed), settings()
    names = {"issue_types": {r["issue_type_id"]: r["name"] for r in rows_seed["issue_types"]},
             "priorities": {r["priority_id"]: r["name"] for r in rows_seed["priorities"]},
             "departments": {r["department_id"]: r["name"] for r in rows_seed["departments"]}}
    levels = {r["name"]: r["level"] for r in rows_seed["priorities"]}
    labels = read_labels(args.labels, list(names["issue_types"].values()), list(levels)) if args.labels else None
    models = f"vision={VISION_MODEL}; local={cfg.ollama_model}"

    if args.dry_run:
        for photo in photos:
            _, info = image_block(photo)
            print(f"{photo.name}: {info['original_size']} -> {info['sent_size']}")
        try:
            api_key()
            key = "present"
        except SystemExit:
            key = "MISSING"
        from app.classify import _reference_data  # the classifier's own DB reads, against the stand-in
        ref = _reference_data(admin)
        print(f"\nclassify() reads via stand-in: {len(ref['departments'])} active departments, "
              f"{len(ref['issue_types'])} issue types, {len(ref['priorities'])} priorities")
        print(f"\nPhotos ready        : {len(photos)} in {args.photos_dir}")
        print(f"Vision step         : {VISION_MODEL}, image + this instruction only:\n  {INSTRUCTION}")
        print(f"Local step          : backend/app/classify.py unchanged, OLLAMA_MODEL={cfg.ollama_model}, "
              f"ai_enabled={cfg.ai_enabled}, threshold {cfg.ai_confidence_threshold}")
        print(f"Ollama has model    : {ollama_has(cfg.ollama_model)}")
        print(f"Seed stand-in       : {len(rows_seed['departments'])} departments, {len(rows_seed['issue_types'])} "
              f"issue types, {len(rows_seed['priorities'])} priorities (read-only, no database connection)")
        print(f"Anthropic key       : {key} (value not shown)")
        print(f"Labels              : {f'{len(labels)} rows, all valid' if labels is not None else 'none (no scoring)'}")
        print(f"Output              : {args.out_dir / 'chain.csv'}"
              f"{' (ALREADY EXISTS: the real run will refuse)' if (args.out_dir / 'chain.csv').exists() else ''}")
        print("\nDRY RUN: no vision or Ollama call made.")
        return

    out_csv, raw_dir = args.out_dir / "chain.csv", args.out_dir / "raw_chain"
    if out_csv.exists() or (raw_dir.exists() and any(raw_dir.iterdir())):
        raise SystemExit(f"{out_csv} or {raw_dir} already exists. Move it first so nothing is lost.")
    raw_dir.mkdir(parents=True, exist_ok=True)
    if ollama_has(cfg.ollama_model) != "yes":
        print(f"WARNING: Ollama model {cfg.ollama_model} not available; local steps will be FAILED.")

    import anthropic
    client = anthropic.Anthropic(api_key=api_key(), max_retries=MAX_RETRIES)
    rows = []
    for i, photo in enumerate(photos, start=1):  # one photo at a time
        start = time.perf_counter()
        vision = describe(client, anthropic, photo, raw_dir)
        text = "" if vision["status"] != "OK" else vision["description"]  # failed vision: no description
        local = local_step(text, admin, cfg, names)
        row = {"filename": photo.name, "description": vision["description"],
               **{k: local[k] for k in ("issue_type", "priority", "department", "ai_routing_status")},
               "vision_seconds": f"{vision['seconds']:.3f}" if vision["seconds"] is not None else FAILED,
               "local_seconds": f"{local['local_seconds']:.3f}",
               "total_seconds": f"{time.perf_counter() - start:.3f}",
               "models": f"{models}; classifier_confidence={local['confidence']}"}
        rows.append(row)
        print(f"[{i}/{len(photos)}] {photo.name}: vision {vision['status']}, "
              f"{row['issue_type']} / {row['priority']} / {row['ai_routing_status']}")
        with out_csv.open("w", newline="", encoding="utf-8") as f:  # rewritten each photo: a crash loses nothing
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)

    print(f"\n{len(rows)} photos -> {out_csv}")
    if labels is not None:
        score(rows, labels, levels)


if __name__ == "__main__":
    main()
