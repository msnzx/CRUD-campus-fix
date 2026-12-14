"""Batch 5 smoke test: 3 VALIDATION tickets through one Ollama model. SYNTHETIC/RESEARCH-ONLY.

Never reads the Experiment 3 test set. Payload identical to Experiment 3's C0 caller (C0 system prompt, ticket text
as the user message, think false, temperature 0, production JSON regex). Only checks that the model answers with
parseable JSON in the allowed label space; it is not an evaluation and its accuracy is not reported as a result.

  python batch5_smoke.py --model campusfix-b5-b0
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import random
import re
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
VAL = HERE.parent / "kaggle" / "dataset" / "validation_chat.jsonl"
VAL_SHA = "658b0b7953f54ac251b0320eae12d458d15b8933729abecf26189deeecee5a68"
URL = "http://127.0.0.1:11434"
SEED = 20261121
PRIORITIES = {"LOW", "MEDIUM", "HIGH", "URGENT", "NEEDS_REVIEW"}


def eastern_ok() -> tuple[bool, str]:
    """Same rule as Experiment 3 (US DST since 2007): blocked 09:00-16:15 ET, no start within 15 min of 09:00."""
    utc = dt.datetime.now(dt.timezone.utc)
    y = utc.year

    def nth_sunday(m, n):
        d = dt.date(y, m, 1)
        return d + dt.timedelta(days=(6 - d.weekday()) % 7 + 7 * (n - 1))
    start = dt.datetime.combine(nth_sunday(3, 2), dt.time(7), dt.timezone.utc)
    end = dt.datetime.combine(nth_sunday(11, 1), dt.time(6), dt.timezone.utc)
    et = utc + dt.timedelta(hours=-4 if start <= utc < end else -5)
    m = et.hour * 60 + et.minute
    if 9 * 60 - 15 <= m < 16 * 60 + 15:
        return False, f"{et:%H:%M} ET is in the blocked window"
    return True, f"{et:%H:%M} ET"


def free_gb() -> float:
    import ctypes

    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    s = MS()
    s.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
    return s.ullAvailPhys / 2**30


def post(path, payload, timeout=300):
    req = urllib.request.Request(URL + path, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    a = ap.parse_args()
    if hashlib.sha256(VAL.read_bytes()).hexdigest() != VAL_SHA:
        sys.exit("REFUSED: validation file changed")
    ok, why = eastern_ok()
    if not ok:
        print(f"RUN-WINDOW GATE: {why}; not starting")
        return 3
    if free_gb() < 4.0:
        print(f"PREFLIGHT FAIL: {free_gb():.2f} GB free < 4 GB; not starting")
        return 5
    rows = [json.loads(l) for l in VAL.read_text(encoding="utf-8").splitlines() if l.strip()]
    pick = random.Random(SEED).sample(rows, 3)
    out = []
    try:
        for r in pick:
            payload = {"model": a.model, "stream": False, "think": False, "keep_alive": "5m",
                       "messages": r["messages"][:2], "options": {"temperature": 0}}
            t = time.perf_counter()
            content = post("/api/chat", payload)["message"]["content"]
            m = re.search(r"\{.*\}", content.strip(), re.S)
            obj = json.loads(m.group(0)) if m else {}
            out.append({"ticket_id": r["ticket_id"], "seconds": round(time.perf_counter() - t, 2), "raw": content,
                        "parsed": bool(m), "priority_allowed": obj.get("priority") in PRIORITIES,
                        "gold_priority": r["gold_priority"], "pred_priority": obj.get("priority")})
    finally:
        try:
            post("/api/generate", {"model": a.model, "keep_alive": 0}, timeout=60)
        except Exception:  # noqa: BLE001
            pass
    rep = {"model": a.model, "window": why, "tickets": out,
           "pass": all(x["parsed"] and x["priority_allowed"] for x in out)}
    p = HERE / f"SMOKE_{a.model}.json"
    p.write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))
    return 0 if rep["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
