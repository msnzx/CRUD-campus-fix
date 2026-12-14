"""Can Claude vision identify the problem in a photo with no hints?

For each photo in eval/vision/photos/, send ONLY the resized image and one fixed
instruction to the model. No file name, labels, issue types, priorities or caption.

Usage (from the repository root):
    python eval/vision/describe_only.py --dry-run            # checks the images only, no API call
    python eval/vision/describe_only.py                      # the real run (billed, one call per photo)
    python eval/vision/describe_only.py --timing [--dry-run] # same, timed, into results_timing/

Writes <out>/descriptions.csv (filename, description) and keeps every raw response in
<out>/raw_describe/, where <out> is results/ (or results_timing/ with --timing).
A failed photo gets the description "FAILED: <reason>"; nothing is skipped.
With --timing it also writes timing.csv and timing_summary.txt. All of it is gitignored.
Photos are sent one at a time, never concurrently.
"""
import argparse
import csv
import json
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

from run_eval import EFFORT, HERE, MAX_RETRIES, PHOTOS, RESULTS, api_key, image_block

MODEL = "claude-sonnet-5-5"
MAX_TOKENS = 4096
INSTRUCTION = ("This photo was submitted with a campus maintenance or IT report. In 2 to 4 sentences, "
               "say what is visibly wrong, including any text on screens or signs. If nothing looks "
               "wrong, say so. Do not describe people or faces.")
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
TIMING_RESULTS = HERE / "results_timing"


def describe(client, anthropic, photo: Path, raw_dir: Path) -> dict:
    """One photo -> {description, seconds, resize_seconds, tokens, status}. Never raises.

    `seconds` times only the API request (it includes any retries the SDK makes),
    not image loading or resizing, which is `resize_seconds`.
    """
    out = {"filename": photo.name, "seconds": None, "resize_seconds": None,
           "input_tokens": 0, "output_tokens": 0, "status": "FAILED"}
    raw = {"filename": photo.name, "requested_model": MODEL, "instruction": INSTRUCTION,
           "time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    try:
        start = time.perf_counter()
        image, raw["image"] = image_block(photo)
        out["resize_seconds"] = time.perf_counter() - start
        start = time.perf_counter()
        try:
            response = client.messages.create(
                model=MODEL, max_tokens=MAX_TOKENS, output_config={"effort": EFFORT},
                messages=[{"role": "user", "content": [image, {"type": "text", "text": INSTRUCTION}]}])
        finally:
            out["seconds"] = time.perf_counter() - start
        raw["response"] = response.model_dump(mode="json")
        out.update(input_tokens=response.usage.input_tokens, output_tokens=response.usage.output_tokens)
        text = " ".join(b.text.strip() for b in response.content if b.type == "text").strip()
        if response.stop_reason != "end_turn":
            description = f"FAILED: stop_reason {response.stop_reason}"
        elif not text:
            description = "FAILED: empty response"
        else:
            description, out["status"] = text, "OK"
    except anthropic.APIError as error:  # raised after the SDK's retries are used up
        description = f"FAILED: {type(error).__name__}: {getattr(error, 'message', error)}"
    except Exception as error:  # unreadable image, unexpected response shape, ...
        description = f"FAILED: {type(error).__name__}: {error}"
    out["description"] = raw["description"] = description
    raw["seconds"], raw["resize_seconds"] = out["seconds"], out["resize_seconds"]
    (raw_dir / f"{photo.name}.json").write_text(json.dumps(raw, indent=1), encoding="utf-8")
    return out


def timing_summary(results: list[dict]) -> str:
    times = [r["seconds"] for r in results if r["seconds"] is not None]
    resize = [r["resize_seconds"] for r in results if r["resize_seconds"] is not None]
    failed = sum(r["status"] != "OK" for r in results)
    if not times:
        return "No API call completed, so there are no timings.\n"
    p90 = statistics.quantiles(times, n=10, method="inclusive")[8] if len(times) > 1 else times[0]
    lines = [
        f"API calls timed: {len(times)} ({failed} FAILED, included below)",
        f"median {statistics.median(times):.2f} s | mean {statistics.mean(times):.2f} s | "
        f"90th percentile {p90:.2f} s",
        f"fastest {min(times):.2f} s | slowest {max(times):.2f} s",
        f"first call {times[0]:.2f} s ({results[0]['filename']}); may include a slow start",
        f"resize step (load + resize + JPEG encode): mean {statistics.mean(resize):.3f} s per photo",
        "Times are wall-clock around the API request only, one photo at a time; they include SDK retries if any.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="check the images only, no API call")
    parser.add_argument("--timing", action="store_true", help="time each call; write to results_timing/")
    parser.add_argument("--photos-dir", type=Path, default=PHOTOS, help="folder of photos (default: photos/)")
    parser.add_argument("--out-dir", type=Path, help="results folder (default: results/, or results_timing/ with --timing)")
    args = parser.parse_args()

    photos = sorted(p for p in args.photos_dir.glob("*") if p.suffix.lower() in IMAGE_TYPES)
    other = sorted(p.name for p in args.photos_dir.glob("*") if p.is_file() and p.suffix.lower() not in IMAGE_TYPES)
    if other:  # e.g. iPhone .heic files, which Pillow cannot open without an extra package
        print(f"NOTE: {len(other)} file(s) skipped, not a supported image type ({', '.join(sorted(IMAGE_TYPES))}): "
              + ", ".join(other))
    if not photos:
        raise SystemExit(f"No photos in {args.photos_dir}.")

    if args.dry_run:
        resize = []
        for photo in photos:
            start = time.perf_counter()
            _, info = image_block(photo)
            resize.append(time.perf_counter() - start)
            print(f"{photo.name}: {info['original_size']} -> {info['sent_size']}, {info['sent_bytes']:,} bytes")
        print(f"\nOK: {len(photos)} photos ready; resize step mean {statistics.mean(resize):.3f} s per photo.")
        print(f"Each request would contain only the image and this instruction:\n  {INSTRUCTION}\nNo API call made.")
        return

    out_dir = args.out_dir or (TIMING_RESULTS if args.timing else RESULTS)
    descriptions, raw_dir = out_dir / "descriptions.csv", out_dir / "raw_describe"
    if descriptions.exists() or (raw_dir.exists() and any(raw_dir.iterdir())):
        raise SystemExit(f"{out_dir.name}/ already has results. Move them first so nothing is lost.")
    raw_dir.mkdir(parents=True, exist_ok=True)

    import anthropic
    client = anthropic.Anthropic(api_key=api_key(), max_retries=MAX_RETRIES)
    results = []
    for i, photo in enumerate(photos, start=1):  # strictly one at a time
        result = describe(client, anthropic, photo, raw_dir)
        results.append(result)
        took = f" {result['seconds']:.2f} s" if result["seconds"] is not None else ""
        print(f"[{i}/{len(photos)}] {photo.name}: {result['status']}{took}")
        with descriptions.open("w", newline="", encoding="utf-8") as f:  # rewritten each photo: a crash loses nothing
            writer = csv.writer(f)
            writer.writerow(["filename", "description"])
            writer.writerows([r["filename"], r["description"]] for r in results)
        if args.timing:
            with (out_dir / "timing.csv").open("w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["filename", "seconds", "input_tokens", "output_tokens", "status"])
                writer.writerows([r["filename"], f"{r['seconds']:.3f}" if r["seconds"] is not None else "",
                                  r["input_tokens"], r["output_tokens"], r["status"]] for r in results)

    failed = sum(r["status"] != "OK" for r in results)
    print(f"\n{len(photos) - failed} described, {failed} FAILED -> {descriptions}")
    if args.timing:
        summary = timing_summary(results)
        (out_dir / "timing_summary.txt").write_text(summary, encoding="utf-8")
        print("\n" + summary)


if __name__ == "__main__":
    main()
