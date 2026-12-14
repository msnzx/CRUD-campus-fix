"""Step 2: ask Claude to classify each labelled photo, keep every raw response, and score the answers.

Run only after labels.csv is filled in. From the repository root:
    python -m pip install -r eval/vision/requirements.txt
    python eval/vision/run_eval.py --dry-run     # checks labels and images, no API call, no cost
    python eval/vision/run_eval.py               # the real run (billed)

The API key is read from ANTHROPIC_API_KEY in the environment or in the repository's .env.
It is never printed or written anywhere.

Each request contains only the resized image and the allowed values: no file name, no caption.
Every response (or error) is saved to eval/vision/results/raw/, and the scores go to
eval/vision/results/report.md. Both folders are gitignored.
"""
import argparse
import base64
import csv
import hashlib
import io
import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import catalog

HERE = Path(__file__).resolve().parent
PHOTOS = HERE / "photos"
RESULTS = HERE / "results"
RAW = RESULTS / "raw"

MODEL = "claude-sonnet-5-5"
PRICE_PER_MTOK = {"input": 2.00, "output": 10.00}  # USD list price for this model; thinking counts as output
EFFORT = "high"            # the API default for this model, set explicitly so the report can state it
MAX_TOKENS = 4096
MAX_SIDE = 1568            # long side, in pixels
MAX_RETRIES = 6            # the SDK retries 429, 5xx and connection errors with exponential backoff
UNCLEAR = "UNCLEAR"
HIGH_CONFIDENCE = 0.8      # answers at or above this count as "high confidence" in the report
FAILED = "FAILED"


def api_key() -> str:
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    env_file = catalog.REPO / ".env"
    if not key and env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            name, sep, value = line.partition("=")
            if sep and name.strip() == "ANTHROPIC_API_KEY":
                key = value.strip().strip("'\"")
    if not key:
        raise SystemExit(f"ANTHROPIC_API_KEY is missing. Add the line ANTHROPIC_API_KEY=<your key> to "
                         f"{env_file} (gitignored), or set it in your shell, then run again.")
    return key


def read_labels(path: Path, issue_types: list[str], priority_names: list[str]) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:  # utf-8-sig: Excel may add a BOM
        rows = [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]
    problems = []
    for line, row in enumerate(rows, start=2):
        if not (PHOTOS / row["filename"]).is_file():
            problems.append(f"line {line}: photo not found: {row['filename']}")
        if row["correct_issue_type"] not in issue_types:
            problems.append(f"line {line}: correct_issue_type {row['correct_issue_type']!r} is not an allowed value")
        if row["correct_priority"] not in priority_names:
            problems.append(f"line {line}: correct_priority {row['correct_priority']!r} is not an allowed value")
    if problems:
        raise SystemExit("labels.csv is not ready (see labels_allowed_values.txt):\n  " + "\n  ".join(problems))
    return rows


def image_block(path: Path) -> tuple[dict, dict]:
    """Resize so the long side is at most MAX_SIDE and re-encode as JPEG (this also drops metadata)."""
    from PIL import Image, ImageOps
    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        original = img.size
        img.thumbnail((MAX_SIDE, MAX_SIDE))  # keeps the aspect ratio and never enlarges
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=90)
    data = buffer.getvalue()
    info = {"original_size": original, "sent_size": img.size, "sent_bytes": len(data),
            "sent_sha256": hashlib.sha256(data).hexdigest()}
    block = {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                         "data": base64.standard_b64encode(data).decode("ascii")}}
    return block, info


def request_text(issue_types: list[str], priority_names: list[str]) -> str:
    return ("Classify the maintenance problem shown in this photo.\n"
            f"issue_type: one of {json.dumps(issue_types)}, or \"{UNCLEAR}\" if the photo does not show enough to decide.\n"
            f"priority: one of {json.dumps(priority_names)} (lowest to highest).\n"
            "confidence: a number from 0 to 1 for how sure you are of the issue_type.\n"
            "reason: one sentence on what in the photo supports your answer.")


def answer_schema(issue_types: list[str], priority_names: list[str]) -> dict:
    return {"type": "object",
            "properties": {"issue_type": {"type": "string", "enum": issue_types + [UNCLEAR]},
                           "priority": {"type": "string", "enum": priority_names},
                           "confidence": {"type": "number"},
                           "reason": {"type": "string"}},
            "required": ["issue_type", "priority", "confidence", "reason"],
            "additionalProperties": False}


def classify(client, anthropic, row, text, schema) -> dict:
    """One photo -> one result dict. Never raises: any problem becomes status FAILED."""
    result = {"filename": row["filename"], "status": FAILED, "input_tokens": 0, "output_tokens": 0}
    raw = {"filename": row["filename"], "requested_model": MODEL,
           "time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    try:
        image, raw["image"] = image_block(PHOTOS / row["filename"])
        response = client.messages.create(
            model=MODEL, max_tokens=MAX_TOKENS,
            output_config={"effort": EFFORT, "format": {"type": "json_schema", "schema": schema}},
            messages=[{"role": "user", "content": [image, {"type": "text", "text": text}]}])
        raw["response"] = response.model_dump(mode="json")
        result.update(input_tokens=response.usage.input_tokens, output_tokens=response.usage.output_tokens,
                      served_model=response.model)
        if response.stop_reason != "end_turn":
            result["error"] = f"stop_reason {response.stop_reason}"
        else:
            answer = json.loads(next(b.text for b in response.content if b.type == "text"))
            confidence = answer["confidence"]
            if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
                result["error"] = "confidence outside 0 to 1"
            else:
                result.update(status="OK", issue_type=answer["issue_type"], priority=answer["priority"],
                              confidence=float(confidence), reason=answer["reason"])
    except anthropic.APIError as error:  # raised after the SDK's retries are used up
        result["error"] = f"{type(error).__name__}: {getattr(error, 'message', error)}"
    except Exception as error:  # unreadable image, unexpected output shape, ...
        result["error"] = f"{type(error).__name__}: {error}"
    raw["result"] = result
    (RAW / f"{row['filename']}.json").write_text(json.dumps(raw, indent=1), encoding="utf-8")
    return result


def pct(part: int, whole: int) -> str:
    return f"{part}/{whole} ({100 * part / whole:.0f}%)" if whole else "0/0"


def write_report(rows, results, levels, settings) -> None:
    n = len(rows)
    ok = [(row, res) for row, res in zip(rows, results) if res["status"] == "OK"]
    issue_hit = [r["correct_issue_type"] == s["issue_type"] for r, s in ok]
    prio_hit = [r["correct_priority"] == s["priority"] for r, s in ok]
    near = [abs(levels[r["correct_priority"]] - levels[s["priority"]]) <= 1 for r, s in ok]
    high = [hit for (r, s), hit in zip(ok, issue_hit) if s["confidence"] >= HIGH_CONFIDENCE]
    low = [hit for (r, s), hit in zip(ok, issue_hit) if s["confidence"] < HIGH_CONFIDENCE]
    tokens_in = sum(s["input_tokens"] for s in results)
    tokens_out = sum(s["output_tokens"] for s in results)
    cost = tokens_in / 1e6 * PRICE_PER_MTOK["input"] + tokens_out / 1e6 * PRICE_PER_MTOK["output"]
    failed = [s for s in results if s["status"] == FAILED]

    lines = [
        "# Claude vision check: CampusFix incident photos", "",
        f"- Run: {settings['time_utc']}, model requested `{MODEL}`, served "
        f"{', '.join(f'`{m}`' for m in settings['served_models']) or 'n/a'}, effort `{EFFORT}`.",
        f"- Sent per photo: the image only (long side at most {MAX_SIDE} px, JPEG), plus the allowed values. "
        "No file name or caption.",
        f"- Photos: {n}. Accuracy counts FAILED and UNCLEAR answers as wrong; every rate below is out of {n}.", "",
        "## Scores", "",
        "| Measure | Result |", "|---|---|",
        f"| Issue type correct | {pct(sum(issue_hit), n)} |",
        f"| Priority correct | {pct(sum(prio_hit), n)} |",
        f"| Priority within one level | {pct(sum(near), n)} |",
        f"| Answered UNCLEAR | {sum(s['issue_type'] == UNCLEAR for _, s in ok)} |",
        f"| FAILED | {len(failed)} |", "",
        f"## Confidence (issue type, threshold {HIGH_CONFIDENCE})", "",
        "| Group | Correct |", "|---|---|",
        f"| High confidence (>= {HIGH_CONFIDENCE}) | {pct(sum(high), len(high))} |",
        f"| Low confidence (< {HIGH_CONFIDENCE}) | {pct(sum(low), len(low))} |", "",
        "## Confusion list (expected -> predicted, wrong answers only)", "",
    ]
    for title, expected, predicted in (("Issue type", "correct_issue_type", "issue_type"),
                                       ("Priority", "correct_priority", "priority")):
        pairs = Counter((r[expected], s[predicted]) for r, s in ok if r[expected] != s[predicted])
        lines += [f"**{title}**", ""] + [f"- {exp} -> {got}: {count}" for (exp, got), count in pairs.most_common()]
        lines += ["- none"] if not pairs else []
        lines.append("")
    lines += ["## Per photo", "", "| Photo | Expected | Predicted | Confidence |", "|---|---|---|---|"]
    for r, s in zip(rows, results):
        predicted = f"{s['issue_type']} / {s['priority']}" if s["status"] == "OK" else f"FAILED ({s.get('error', '')})"
        conf = f"{s['confidence']:.2f}" if s["status"] == "OK" else ""
        lines.append(f"| {r['filename']} | {r['correct_issue_type']} / {r['correct_priority']} | {predicted} | {conf} |")
    lines += ["", "## Cost estimate", "",
              f"{tokens_in:,} input and {tokens_out:,} output tokens (output includes thinking) "
              f"at ${PRICE_PER_MTOK['input']:.2f} / ${PRICE_PER_MTOK['output']:.2f} per million: about **${cost:.2f}**.", "",
              "## Limits", "",
              f"- {n} photos and one run: a single photo moves a rate by about {100 / n:.0f} points.",
              "- The model's answers can vary between runs; this API does not allow setting a temperature.",
              "- The labels are one person's judgement."]
    (RESULTS / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--labels", type=Path, default=HERE / "labels.csv")
    parser.add_argument("--dry-run", action="store_true", help="check labels and images, no API call")
    args = parser.parse_args()

    issue_types, priorities = catalog.load()
    priority_names = [name for name, _ in priorities]
    rows = read_labels(args.labels, issue_types, priority_names)
    text, schema = request_text(issue_types, priority_names), answer_schema(issue_types, priority_names)

    if args.dry_run:
        for row in rows:
            _, info = image_block(PHOTOS / row["filename"])
            print(f"{row['filename']}: {info['original_size']} -> {info['sent_size']}, {info['sent_bytes']:,} bytes")
        print(f"\nOK: {len(rows)} labelled photos, {len(issue_types)} issue types, {len(priority_names)} priorities. No API call made.")
        return

    if RAW.exists() and any(RAW.iterdir()):
        raise SystemExit(f"{RAW} already has responses. Move or rename results/ first so nothing is lost.")
    RAW.mkdir(parents=True, exist_ok=True)

    import anthropic
    client = anthropic.Anthropic(api_key=api_key(), max_retries=MAX_RETRIES)
    settings = {"time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "model": MODEL,
                "effort": EFFORT, "max_tokens": MAX_TOKENS, "max_side": MAX_SIDE, "request_text": text, "schema": schema}
    (RESULTS / "run_settings.json").write_text(json.dumps(settings, indent=1), encoding="utf-8")

    results = []
    for i, row in enumerate(rows, start=1):
        result = classify(client, anthropic, row, text, schema)
        results.append(result)
        print(f"[{i}/{len(rows)}] {row['filename']}: {result['status']}")

    settings["served_models"] = sorted({r["served_model"] for r in results if r.get("served_model")})
    write_report(rows, results, dict(priorities), settings)
    print(f"\nReport: {RESULTS / 'report.md'}")


if __name__ == "__main__":
    main()
