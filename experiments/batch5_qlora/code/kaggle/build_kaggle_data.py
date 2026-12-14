"""Batch 5 (freeze batch5-v1): build the Kaggle training dataset. SYNTHETIC/RESEARCH-ONLY. Runs locally, no model.

Reads out/train.jsonl and out/validation.jsonl (hashes as recorded in addendum A2), requires the D8 result to be
ACCEPTED, and writes kaggle/dataset/ in chat format:

  system    = Experiment 3's C0 prompt, rebuilt with the frozen prompts3.c0_system and checked against sha bd9ec1c9...
  user      = the ticket text, unchanged (C0 sends the text as-is)
  assistant = {"issue_type":"...","priority":"..."}  (compact JSON, the format C0 asks for and the scorer parses)

Ticket text and labels are copied, never edited. The test set (Experiment 3 cases) is not read.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent                 # batch5_qlora_20261121/kaggle
B5 = HERE.parent
PRIVATE = B5.parent
OUTDIR = HERE / "dataset"
EXPECTED = {
    "train.jsonl": "bec5f8c96f51e554983279d03103b51aaf84acd70b5ed7af59fc8f3bc505b4fb",
    "validation.jsonl": "73191ba445141caba40c8f0e83b798afdd50e38c81eaef8a1cd3d0066613a32d",
}
C0_SHA = "bd9ec1c9796f649903f439d05e20f7d12d7925a2cf4330e7071cbe23830faced"


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> None:
    for name, h in EXPECTED.items():
        if sha_bytes((B5 / "out" / name).read_bytes()) != h:
            sys.exit(f"REFUSED: out/{name} does not match addendum A2")
    d8 = json.loads((B5 / "out" / "review" / "D8_RESULT.json").read_text(encoding="utf-8"))
    if not d8["outcome"].startswith("ACCEPTED") or d8["wrong"] != 0:
        sys.exit("REFUSED: D8 labels not accepted")
    if OUTDIR.exists():
        sys.exit("REFUSED: kaggle/dataset already exists")

    sys.path.insert(0, str(PRIVATE / "exp3_wording_20261119" / "scripts"))
    import prompts3  # frozen Experiment 3 module (C0 = Experiment 2's U1 prompt)
    ref = json.loads((PRIVATE / "bench_20261115" / "data" / "reference_data.json").read_text(encoding="utf-8"))
    system = prompts3.c0_system([i["name"] for i in ref["issue_types"]], ref)
    if sha_bytes(system.encode()) != C0_SHA:
        sys.exit("REFUSED: rebuilt C0 prompt hash differs")

    OUTDIR.mkdir(parents=True)
    manifest = {"freeze": "batch5-v1", "c0_system_sha256": C0_SHA, "files": {}, "counts": {}}
    for split, name in (("train", "train.jsonl"), ("validation", "validation.jsonl")):
        rows = [json.loads(l) for l in (B5 / "out" / name).read_text(encoding="utf-8").splitlines() if l.strip()]
        out = []
        for t in rows:
            target = json.dumps({"issue_type": t["issue_type"], "priority": t["priority"]},
                                ensure_ascii=False, separators=(",", ":"))
            out.append({"ticket_id": t["ticket_id"], "split": split,
                        "gold_issue_type": t["issue_type"], "gold_priority": t["priority"],
                        "messages": [{"role": "system", "content": system},
                                     {"role": "user", "content": t["text"]},
                                     {"role": "assistant", "content": target}]})
        p = OUTDIR / f"{split}_chat.jsonl"
        p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out), encoding="utf-8", newline="\n")
        manifest["files"][p.name] = sha_bytes(p.read_bytes())
        manifest["counts"][split] = len(out)
    (OUTDIR / "DATA_MANIFEST.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
