"""Step 1: list the incident photos and write a blank labels.csv to fill in by hand.

Usage (from the repository root):
    python eval/vision/make_template.py --zip "<path to the Drive zip>"   # first time: copies the photos in
    python eval/vision/make_template.py                                  # photos already in eval/vision/photos/

Writes:
    eval/vision/labels.csv                 filename, correct_issue_type, correct_priority, notes (last three blank)
    eval/vision/labels_allowed_values.txt  the exact allowed names, read from the seed migrations

Photos are copied to eval/vision/photos/, which is gitignored: they never go into git.
"""
import argparse
import csv
import hashlib
import zipfile
from pathlib import Path

import catalog

HERE = Path(__file__).resolve().parent
PHOTOS = HERE / "photos"
LABELS = HERE / "labels.csv"
ALLOWED = HERE / "labels_allowed_values.txt"
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp", ".gif"}


def copy_from_zip(zip_path: Path) -> None:
    """Copy every image in the zip into photos/, flattening folders. Never overwrites."""
    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    print(f"zip sha256: {digest}")
    PHOTOS.mkdir(exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            name = Path(info.filename).name
            if info.is_dir() or Path(name).suffix.lower() not in IMAGE_TYPES:
                continue
            target = PHOTOS / name
            if target.exists():
                raise SystemExit(f"{target.name} already exists in photos/; not overwriting.")
            target.write_bytes(z.read(info))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zip", type=Path, help="Drive zip to copy the photos from")
    args = parser.parse_args()

    if args.zip:
        copy_from_zip(args.zip)
    photos = sorted(p.name for p in PHOTOS.glob("*") if p.suffix.lower() in IMAGE_TYPES)
    if not photos:
        raise SystemExit(f"No photos in {PHOTOS}. Run with --zip first.")
    if LABELS.exists():
        raise SystemExit(f"{LABELS.name} already exists; not overwriting your labels.")

    with LABELS.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["filename", "correct_issue_type", "correct_priority", "notes"])
        writer.writerows([name, "", "", ""] for name in photos)

    issue_types, priorities = catalog.load()
    lines = [f"Allowed values for labels.csv (read from {catalog.MIGRATIONS.relative_to(catalog.REPO).as_posix()})",
             "", f"correct_issue_type ({len(issue_types)}):", *issue_types,
             "", f"correct_priority ({len(priorities)}, lowest to highest):", *(n for n, _ in priorities), ""]
    ALLOWED.write_text("\n".join(lines), encoding="utf-8")

    print(f"{len(photos)} photos -> {LABELS}")
    print(f"{len(issue_types)} issue types, {len(priorities)} priorities -> {ALLOWED}")


if __name__ == "__main__":
    main()
