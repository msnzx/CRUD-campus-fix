"""Merge a draft label file into labels.csv.

Usage (from the repository root):
    python eval/vision/merge_labels.py                  # reads eval/vision/draft_labels.csv

Rows are matched by file name stem, ignoring the extension and letter case. Only
correct_issue_type, correct_priority and notes are filled; "DRAFT" is kept in notes.
Every value must exactly match an allowed value (read from the seed migrations).
If any does not, nothing is written: the mismatches are listed with the closest
allowed value, for you to decide.
"""
import argparse
import csv
import difflib
from pathlib import Path

import catalog

HERE = Path(__file__).resolve().parent
FIELDS = ["filename", "correct_issue_type", "correct_priority", "notes"]


def stem(name: str) -> str:
    return Path(name.strip()).stem.strip().casefold()


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:  # utf-8-sig: Excel may add a BOM
        reader = csv.DictReader(f)
        columns = reader.fieldnames or []
        key = "filename_stem" if "filename" not in columns and "filename_stem" in columns else "filename"
        missing = [c for c in FIELDS if (key if c == "filename" else c) not in columns]
        if missing:
            raise SystemExit(f"{path.name} is missing column(s): {', '.join(missing)}")
        return [{k: (row.get(key if k == "filename" else k) or "").strip() for k in FIELDS} for row in reader]


def with_draft_marker(notes: str) -> str:
    if "DRAFT" in notes:
        return notes
    return f"DRAFT; {notes}" if notes else "DRAFT"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--draft", type=Path, default=HERE / "draft_labels.csv")
    parser.add_argument("--labels", type=Path, default=HERE / "labels.csv")
    args = parser.parse_args()
    if not args.draft.is_file():
        raise SystemExit(f"Draft not found: {args.draft}")

    issue_types, priorities = catalog.load()
    allowed = {"correct_issue_type": issue_types, "correct_priority": [n for n, _ in priorities]}
    labels, draft = read_csv(args.labels), read_csv(args.draft)

    by_stem, duplicates = {}, []
    for row in draft:
        key = stem(row["filename"])
        if key in by_stem:
            duplicates.append(row["filename"])
        by_stem[key] = row
    photo_stems = {stem(r["filename"]) for r in labels}

    mismatches = []
    for row in draft:
        for column, values in allowed.items():
            value = row[column]
            if value not in values:
                closest = difflib.get_close_matches(value, values, n=1, cutoff=0.0)
                mismatches.append((row["filename"], column, value, closest[0] if closest else "?"))

    unknown = [r["filename"] for r in draft if stem(r["filename"]) not in photo_stems]
    unmatched = [r["filename"] for r in labels if stem(r["filename"]) not in by_stem]

    print(f"Draft rows: {len(draft)}, photos: {len(labels)}, matched: {len(labels) - len(unmatched)}")
    if duplicates:
        print("\nDuplicate stems in the draft (fix before merging):", *duplicates, sep="\n  ")
    if unknown:
        print("\nDraft stems with no matching photo:", *unknown, sep="\n  ")
    if unmatched:
        print("\nPhotos with no draft row (left blank):", *unmatched, sep="\n  ")
    if mismatches:
        print("\nValues that are not an exact allowed value (draft row | column | value -> closest allowed):")
        for filename, column, value, closest in mismatches:
            print(f"  {filename} | {column} | {value!r} -> {closest!r}")
    if mismatches or duplicates:
        raise SystemExit("\nNothing written. Decide each value above, then run again.")

    for row in labels:
        source = by_stem.get(stem(row["filename"]))
        if source:
            row.update(correct_issue_type=source["correct_issue_type"],
                       correct_priority=source["correct_priority"],
                       notes=with_draft_marker(source["notes"]))
    with args.labels.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(labels)
    print(f"\nMerged into {args.labels}")


if __name__ == "__main__":
    main()
