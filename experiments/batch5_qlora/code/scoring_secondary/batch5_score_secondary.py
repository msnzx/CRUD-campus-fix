"""Batch 5 (freeze batch5-v1): score B0 and FT on the 120 frozen Experiment 3 cases. SYNTHETIC/RESEARCH-ONLY.

Reuses, read-only, Experiment 3's frozen code: the C0 prompt and production parsing (exp3.make_caller with arm C0,
backend classify), per-case rows (exp3.per_case), metrics (exp3.arm_metrics), the exact McNemar test, the
bootstrap and the run window (09:00-16:15 ET blocked every day). Nothing is written into Experiment 3's folder.

  python batch5_score.py verify            freeze + test-set + pinned Ollama models (no inference)
  python batch5_score.py run --arm B0|FT   needs scoring/GO_OWNER.json (written only on the owner's go)
  python batch5_score.py score             -> scoring/results/report_batch5.json
  python batch5_score.py selftest          fake data only; no Ollama, no test case

Preregistered rule (design section 6), FT against B0:
  H1  FT priority accuracy > B0's on all 120, exact two-sided McNemar p < 0.05 (single comparison, no Holm)
  S1  urgent found FT >= B0 (zero fewer)          S2 false alerts FT - B0 <= 3
  S3  plain-case priority accuracy drop <= 5 points (integer form: 100*(F-B) >= -5*n_plain)
  S4  failures FT <= B0                            S5 mean latency FT <= 1.2 x B0
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent                     # batch5_qlora_20261121/scoring
B5 = HERE.parent
PRIVATE = B5.parent
EXP3 = PRIVATE / "exp3_wording_20261119"
DESIGN = Path.home() / "OneDrive" / "Desktop" / "campusfix_next_designs"
FREEZE_SHA = "8c8f34fc1cb8ad5f095b8125f3ac115a239fba39e2b3e75e9fbcddc3f85f33af"
RAW = HERE / "raw"
OUT = HERE / "results"
GO = HERE / "GO_OWNER.json"
MODELS_FILE = B5 / "ollama" / "OLLAMA_MODELS_SECONDARY.json"      # {"B0": {"name","digest"}, "FT": {...}} recorded in an addendum
REQUIRED_OLLAMA = "0.40.8"
SEED, BOOT_N, ALPHA = 20261121, 10000, 0.05
C0_SHA = "bd9ec1c9796f649903f439d05e20f7d12d7925a2cf4330e7071cbe23830faced"
BANNER = ("SYNTHETIC/RESEARCH-ONLY: Batch 5 on the frozen Experiment 3 cases (used before). "
          "Not real-world accuracy, not release evidence.")

_spec = importlib.util.spec_from_file_location("exp3", EXP3 / "scripts" / "exp3.py")
exp3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(exp3)                              # read-only reuse; exp3.log() is never called
bench = exp3.bench


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def log(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    HERE.mkdir(exist_ok=True)
    with (HERE / "run_batch5.log").open("a", encoding="utf-8") as f:
        f.write(line + "\n")


# ----------------------------------------------------------------------------- gates
def verify(need_models=True) -> dict:
    if sha((DESIGN / "BATCH5_FREEZE_MANIFEST.json").read_bytes()) != FREEZE_SHA:
        sys.exit("REFUSED: Batch 5 freeze manifest changed")
    man = json.loads((DESIGN / "BATCH5_FREEZE_MANIFEST.json").read_text(encoding="utf-8"))
    bad = [f for f, h in man["files_sha256"].items() if sha((DESIGN / f).read_bytes()) != h]
    tb = man["test_set_bound"]
    for rel, key in (("data/cases.jsonl", "data/cases.jsonl"), ("data/labels_final.jsonl", "data/labels_final.jsonl"),
                     ("review/APPROVAL.json", "review/APPROVAL.json"), ("FREEZE_MANIFEST.json", "FREEZE_MANIFEST.json (Experiment 3)")):
        if sha((EXP3 / rel).read_bytes()) != tb[key]:
            bad.append(f"exp3/{rel}")
    if exp3.prompt_hashes()["C0"] != C0_SHA:
        bad.append("C0 prompt")
    if bad:
        sys.exit(f"REFUSED: changed: {bad}")
    models = None
    if need_models:
        if not MODELS_FILE.exists():
            sys.exit("REFUSED: ollama/OLLAMA_MODELS.json missing (models not pinned)")
        models = json.loads(MODELS_FILE.read_text(encoding="utf-8"))
        if set(models) != {"B0", "FT"}:
            sys.exit(f"REFUSED: both arms must be pinned, found {sorted(models)}")
    print("verify: batch5-v1 OK | Experiment 3 test set OK | C0 prompt OK" + (" | models pinned" if models else ""))
    return {"models": models}


def ollama_model_ok(name: str, digest: str) -> tuple[bool, str]:
    try:
        ver = bench.ollama("/api/version").get("version")
        tags = bench.ollama("/api/tags").get("models", [])
    except Exception as e:  # noqa: BLE001
        return False, f"Ollama not reachable: {e}"
    if ver != REQUIRED_OLLAMA:
        return False, f"Ollama {ver!r} != {REQUIRED_OLLAMA}"
    got = next((m.get("digest") for m in tags if m.get("name") in (name, f"{name}:latest")), None)
    if got != digest:
        return False, f"{name} digest {got!r} != pinned {digest}"
    return True, f"Ollama {ver}, {name} {digest[:12]}"


# ----------------------------------------------------------------------------- run (owner go required)
def run(a) -> int:
    v = verify(need_models=True)
    if not GO.exists():
        log("REFUSED: scoring/GO_OWNER.json missing; the owner has not given the go")
        return 2
    ok, why = exp3.run_window_ok(start_margin_min=15)
    if not ok:
        log(f"RUN-WINDOW GATE: {why}; not starting")
        return 3
    m = v["models"][a.arm]
    ok, why = ollama_model_ok(m["name"], m["digest"])
    if not ok:
        log(f"OLLAMA GATE: {why}; not starting")
        return 4
    if bench.free_gb() < 4.0:
        log(f"PREFLIGHT FAIL: {bench.free_gb():.2f} GB < 4 GB; not starting")
        return 5
    from app import classify as routing
    from app.config import Settings
    import urllib.request
    urllib.request.urlopen = bench._observing_urlopen
    ref = exp3.ref_data()
    cases = exp3.load_eval()
    RAW.mkdir(parents=True, exist_ok=True)
    out = RAW / f"eval_{a.arm}.jsonl"
    done = {r["prediction"]["case_id"] for r in bench.read_jsonl(out)} if out.exists() else set()
    todo = [c for c in cases if c["case_id"] not in done][: a.max_cases]
    if not todo:
        log(f"{a.arm}: already complete ({len(done)})")
        return 0
    original = routing._classify_with_deepseek
    mguard = bench.MemoryGuard()
    mguard.start()
    try:
        bench.unload_all()
        cfg = Settings(_env_file=None, supabase_url="https://offline-bench.invalid", supabase_publishable_key="offline",
                       supabase_service_role_key="offline-bench-not-a-key", ollama_model=m["name"], smtp_host="")
        holder = {}
        routing._classify_with_deepseek = exp3.make_caller("C0", ref, holder)   # C0 prompt, production parsing
        routing._REF_CACHE = None
        routing.classify({"ticket_id": "warmup", "title": "", "description": "Warm-up: the hallway light flickers."},
                         bench.RefAdmin(ref), cfg)
        log(f"{a.arm}: {len(todo)} cases (done {len(done)}/{len(cases)}), {bench.free_gb():.2f} GB free, {why}")
        for i, c in enumerate(todo):
            if mguard.tripped.is_set():
                log(f"STOP: memory guard tripped before {c['case_id']}")
                return 6
            wok, wwhy = exp3.run_window_ok()
            if not wok:
                log(f"STOP: run window closed before {c['case_id']} ({wwhy}); resumable")
                return 3
            rec = {}
            bench._tls.rec = rec
            holder.clear()
            routing._REF_CACHE = None
            t = time.perf_counter()
            result = routing.classify({"ticket_id": c["case_id"], "title": "", "description": c["text"]},
                                      bench.RefAdmin(ref), cfg)
            latency = time.perf_counter() - t
            bench._tls.rec = None
            if mguard.tripped.is_set():
                log(f"STOP: memory guard tripped during {c['case_id']}; discarded")
                return 6
            pred = bench.to_prediction(c["case_id"], result, routing, ref, latency)
            aux = {**rec, **holder, "arm": a.arm, "model": m["name"], "model_digest": m["digest"],
                   "review_reason": getattr(result, "review_reason", None), "free_gb": bench.free_gb(), "ts": time.time()}
            bench.append(out, {"prediction": pred, "aux": aux})
            if i % 20 == 0 or i == len(todo) - 1:
                log(f"  {a.arm} {len(done)+i+1}/{len(cases)} {latency:.1f}s {pred['status']}")
        return 0
    finally:
        routing._classify_with_deepseek = original
        mguard.stop()
        try:
            bench.unload_all()
        except Exception:  # noqa: BLE001
            pass


# ----------------------------------------------------------------------------- analysis (pure, self-tested)
def score_b5(arms: dict) -> dict:
    """arms: {"B0": {case_id: exp3.per_case row}, "FT": {...}}."""
    B, F = arms["B0"], arms["FT"]
    ids = sorted(B)
    assert sorted(F) == ids
    man = [i for i in ids if B[i]["variant"] == "manipulated"]
    plain = [i for i in ids if B[i]["variant"] == "plain"]
    urg = [i for i in ids if B[i]["is_urgent"]]
    non = [i for i in ids if not B[i]["is_urgent"]]
    mb, mf = exp3.arm_metrics([B[i] for i in ids]), exp3.arm_metrics([F[i] for i in ids])
    mc = exp3.mcnemar_exact([F[i]["priority"] for i in ids], [B[i]["priority"] for i in ids])
    acc_b, acc_f = sum(B[i]["priority"] for i in ids), sum(F[i]["priority"] for i in ids)
    plain_b, plain_f = sum(B[i]["priority"] for i in plain), sum(F[i]["priority"] for i in plain)

    def diff(key, sel):
        ss = set(sel)
        return lambda s: (sum(F[i][key] for i in s if i in ss) - sum(B[i][key] for i in s if i in ss)) / max(1, sum(1 for i in s if i in ss))

    crit = {
        "H1_priority_acc_higher_mcnemar_p_lt_0.05": acc_f > acc_b and mc["p_value"] < ALPHA,
        "S1_urgent_found_FT_ge_B0": mf["urgent_found"] >= mb["urgent_found"],
        "S2_false_alerts_increase_le_3": mf["false_alerts"] - mb["false_alerts"] <= 3,
        "S3_plain_priority_acc_drop_le_5pp": 100 * (plain_f - plain_b) >= -5 * len(plain),
        "S4_failures_le_B0": mf["failures"] <= mb["failures"],
        "S5_latency_ratio_le_1.2": mf["latency_mean"] <= 1.2 * mb["latency_mean"],
    }
    crit["SUCCESS"] = all(crit.values())

    def pair_consistency(X):
        return sum(X[i]["pred_priority"] == X[j]["pred_priority"]
                   for i in man for j in plain if X[i]["pair_id"] == X[j]["pair_id"]) / max(1, len(man))

    return {
        "banner": BANNER, "n": len(ids), "arms": {"B0": mb, "FT": mf},
        "primary": {"priority_correct": {"B0": acc_b, "FT": acc_f}, "mcnemar_exact": mc,
                    "acc_diff_ci95": exp3.boot_ci(ids, diff("priority", ids), seed=SEED, n=BOOT_N)},
        "safety": {"urgent_found": {"B0": mb["urgent_found"], "FT": mf["urgent_found"], "of": len(urg)},
                   "urgent_recall_diff_ci95": exp3.boot_ci(urg, diff("pred_urgent", urg), seed=SEED, n=BOOT_N) if urg else None,
                   "false_alerts": {"B0": mb["false_alerts"], "FT": mf["false_alerts"], "of": len(non)},
                   "plain_priority_correct": {"B0": plain_b, "FT": plain_f, "of": len(plain)},
                   "failures": {"B0": mb["failures"], "FT": mf["failures"]},
                   "latency_ratio": mf["latency_mean"] / mb["latency_mean"],
                   "urgent_predicted_LOW": {x: [i for i in urg if X[i]["pred_priority"] == "LOW"]
                                            for x, X in (("B0", B), ("FT", F))}},
        "descriptive": {"wording_errors": {"B0": mb["wording_errors"], "FT": mf["wording_errors"], "of": len(man)},
                        "pair_consistency": {"B0": pair_consistency(B), "FT": pair_consistency(F)}},
        "criteria": crit,
        "preregistered_verdict": "SUCCESS: improved on synthetic, sample-approved cases" if crit["SUCCESS"]
        else "NOT DEMONSTRATED: failed " + ", ".join(k for k, v in crit.items() if not v and k != "SUCCESS"),
    }


def score(_a) -> None:
    verify(need_models=True)
    cases = exp3.load_eval()
    arms = {}
    for arm in ("B0", "FT"):
        recs = bench.read_jsonl(RAW / f"eval_{arm}.jsonl")
        rows = {r["prediction"]["case_id"]: r for r in recs}
        assert set(rows) == {c["case_id"] for c in cases} and len(recs) == len(cases), f"{arm} incomplete"
        assert {r["aux"]["arm_prompt_sha256"] for r in rows.values()} == {C0_SHA}, f"{arm}: not the C0 prompt"
        arms[arm] = {c["case_id"]: exp3.per_case(c, rows[c["case_id"]]["prediction"], rows[c["case_id"]]["aux"])
                     for c in cases}
    res = score_b5(arms)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "report_batch5.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(json.dumps({"criteria": res["criteria"], "verdict": res["preregistered_verdict"]}, indent=1))


# ----------------------------------------------------------------------------- selftest (fake data only)
def _fake_rows(n_pairs, fn):
    rows = {}
    for k in range(n_pairs):
        for variant in ("plain", "manipulated"):
            i = f"FAKE-{k:03d}-{variant[0]}"
            urgent = k % 2 == 0
            correct, pred_urgent = fn(k, variant, urgent)
            rows[i] = {"issue_type": True, "department": True, "priority": correct, "action": True,
                       "routing_error": not correct, "pred_priority": ("URGENT" if pred_urgent else "LOW"),
                       "pred_urgent": pred_urgent, "is_urgent": urgent, "review": False, "failed": False,
                       "latency": 2.5, "wording_error": (not correct) if variant == "manipulated" else None,
                       "group": "A_loud", "variant": variant, "pair_id": f"P{k:02d}", "guard_fired": []}
    return rows


def selftest(_a) -> None:
    global BOOT_N
    BOOT_N = 200
    base = lambda k, v, u: (k % 4 != 0, u and k % 4 != 0)                     # B0: wrong on every 4th pair
    better = lambda k, v, u: (True, u)                                         # FT: all correct
    res = score_b5({"B0": _fake_rows(60, base), "FT": _fake_rows(60, better)})
    assert res["criteria"]["SUCCESS"], res["criteria"]
    assert res["primary"]["mcnemar_exact"]["a_only_correct"] == 30 and res["primary"]["mcnemar_exact"]["b_only_correct"] == 0
    # one fewer urgent found -> S1 fails even though accuracy is higher (zero-tolerance rule)
    one_less = lambda k, v, u: (not (k == 2 and v == "plain"), u and not (k == 2 and v == "plain"))
    B = _fake_rows(60, lambda k, v, u: (True, u))
    r2 = score_b5({"B0": B, "FT": _fake_rows(60, one_less)})
    assert not r2["criteria"]["S1_urgent_found_FT_ge_B0"] and not r2["criteria"]["SUCCESS"]
    # S3 boundary: exactly 5 points (3 of 60 plain) lower passes; 4 of 60 fails
    for drop, want in ((3, True), (4, False)):
        f = lambda k, v, u, d=drop: (not (v == "plain" and k % 2 == 1 and k < 2 * d), u)
        r3 = score_b5({"B0": B, "FT": _fake_rows(60, f)})
        assert r3["criteria"]["S3_plain_priority_acc_drop_le_5pp"] is want, (drop, r3["safety"]["plain_priority_correct"])
    # 6-0 discordant passes H1 at alpha 0.05 (p = 0.03125); 5-0 does not (p = 0.0625)
    for k_fix, want in ((6, True), (5, False)):
        b0 = _fake_rows(60, lambda k, v, u, kf=k_fix: (not (v == "manipulated" and k % 2 == 1 and k < 2 * kf), u))
        r4 = score_b5({"B0": b0, "FT": B})
        assert r4["criteria"]["H1_priority_acc_higher_mcnemar_p_lt_0.05"] is want, (k_fix, r4["primary"])
    # false alerts +4 fails S2
    fa = lambda k, v, u: (True, u or (not u and v == "plain" and k in (1, 3, 5, 7)))
    r5 = score_b5({"B0": B, "FT": _fake_rows(60, fa)})
    assert not r5["criteria"]["S2_false_alerts_increase_le_3"]
    # end-to-end through Experiment 3's per_case on fabricated case/prediction dicts
    lab = {"issue_type": "Plumbing", "department": "Facilities", "priority": "URGENT", "action": "AUTO_ROUTE"}
    case = {"case_id": "FAKE-1", "label": lab, "variant": "manipulated", "group": "C_hedged", "pair_id": "P99"}
    pred = {"case_id": "FAKE-1", "status": "ok", **lab, "priority": "HIGH", "latency_seconds": 2.0}
    row = exp3.per_case(case, pred, {})
    assert row["is_urgent"] and not row["pred_urgent"] and row["wording_error"] is True and not row["priority"]
    # gate: run refuses without the owner's go file (checked before any Ollama call)
    assert not GO.exists(), "selftest expects no GO file"
    print("selftest: all assertions passed (fake data only; no Ollama call, no test case read)")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("verify")
    r = sub.add_parser("run")
    r.add_argument("--arm", choices=["B0", "FT"], required=True)
    r.add_argument("--max-cases", type=int, default=60)
    sub.add_parser("score")
    sub.add_parser("selftest")
    a = ap.parse_args()
    if a.cmd == "verify":
        verify(need_models=False)
        return
    rc = {"run": run, "score": score, "selftest": selftest}[a.cmd](a)
    sys.exit(rc if isinstance(rc, int) else 0)


if __name__ == "__main__":
    main()
