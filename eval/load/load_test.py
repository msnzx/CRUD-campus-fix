"""Rehearsal load test for the CampusFix demo. No app code is changed.

What a real run does, in order:
  1. Preflight (read-only): checks Ollama has the model and reports how many
     non-[LOADTEST] tickets are PENDING. The worker started here claims ANY PENDING ticket
     (newest first). The owner waived blocking on this on 2026-11-30, because every ticket
     in the shared database is a test.
  2. Creates or reuses test accounts loadtest-01..NN@caldwell.edu (admin API, email
     pre-confirmed, so Supabase sends no confirmation email).
  3. Starts the app's own backend (uvicorn app.main:app) with OLLAMA_MODEL forced to the
     test model and SMTP_HOST forced blank, so this process never sends email. Its log is
     kept as the worker/Ollama error record.
  4. Creates the tickets as the test accounts, through the same insert the web form uses,
     spread over about 10 seconds; every title starts with [LOADTEST].
  5. Polls each ticket's ai_routing_status until none of ours is PENDING (or a timeout).
     This backend (the deploy branch, which matches the live schema) has no ticket_ai_jobs
     table: FAILED is final, and which worker classified a ticket is not recorded.
  6. Soft-deletes the [LOADTEST] tickets (deleted_at), stops the backend, and writes
     results/<run>/: tickets.csv, summary.md, created.json, backend.log.

Usage (from the repository root; needs backend/.env and the backend's requirements):
    python eval/load/load_test.py --dry-run     # plan + target + read-only checks, no writes
    python eval/load/load_test.py               # the real run
"""
import argparse
import csv
import json
import os
import re
import secrets
import statistics
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BACKEND = REPO / "backend"
RESULTS = Path(__file__).resolve().parent / "results"

PREFIX = "[LOADTEST]"
MODEL = "qwen3:8b"
ACCOUNTS = 5
TICKETS = 30
SPREAD_SECONDS = 10
PORT = 8799
POLL_SECONDS = 1.0
TIMEOUT_SECONDS = 20 * 60
ACCOUNT_RE = re.compile(r"^loadtest-\d{2}@caldwell\.edu$")

ROOMS = ["101", "104", "112", "118", "203", "207", "210", "214", "301", "305", "312", "318", "320"]
SAME_PROBLEM = [
    "The projector in Room {r} won't turn on. The power light stays off and the screen is blank.",
    "Projector in {r} isn't working again, nothing shows on the screen when we press power.",
    "Hi, the ceiling projector in classroom {r} does not power on. We tried the remote and the wall panel.",
    "Room {r}: projector dead. No light, no image. Class starts at 2.",
    "Can someone look at the projector in {r}? It won't start and the lecture slides can't be shown.",
]
UNRELATED = [
    ("Wi-Fi very slow in library", "Wi-Fi on the second floor of the library keeps dropping and pages take a minute to load."),
    ("Printer jam in lab", "The printer in the computer lab has a paper jam and shows an error code on its display."),
    ("Broken chair in lecture hall", "One of the chairs in the back row of the lecture hall has a cracked seat."),
    ("Vending machine kept my money", "The snack vending machine by the gym took my card payment but didn't drop anything."),
]
EMERGENCY_WORDS = re.compile(r"fire|smoke|spark|gas|flood|injur|bleed|weapon|threat|urgent|emergency|trapped", re.I)


def load_env() -> dict:
    env_file = BACKEND / ".env"
    values = {}
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            name, sep, value = line.partition("=")
            if sep and not name.strip().startswith("#"):
                values[name.strip()] = value.strip().strip("'\"")
    return values


def ticket_texts() -> list[tuple[str, str]]:
    """TICKETS texts: slight variations of one problem, plus a few unrelated ones."""
    same = TICKETS - len(UNRELATED)
    texts = []
    for i in range(same):
        room = ROOMS[i % len(ROOMS)]
        texts.append((f"{PREFIX} Projector not working in Room {room}", SAME_PROBLEM[i % len(SAME_PROBLEM)].format(r=room)))
    texts += [(f"{PREFIX} {title}", body) for title, body in UNRELATED]
    assert all(t.startswith(PREFIX) for t, _ in texts)
    assert not any(EMERGENCY_WORDS.search(t + " " + b) for t, b in texts), "a text contains emergency wording"
    return texts


def ollama_has(model: str) -> str:
    try:
        with urllib.request.urlopen("http://localhost:11434/api/tags", timeout=5) as r:
            names = {m["name"] for m in json.load(r)["models"]}
        return "yes" if model in names else f"NO (installed: {', '.join(sorted(names))})"
    except Exception as error:
        return f"NOT REACHABLE ({type(error).__name__})"


def backend_deps() -> str:
    missing = [m for m in ("supabase", "fastapi", "uvicorn", "pydantic_settings") if not _importable(m)]
    return "yes" if not missing else f"NO, missing: {', '.join(missing)} (pip install -r backend/requirements.txt)"


def _importable(module: str) -> bool:
    try:
        __import__(module)
        return True
    except ImportError:
        return False


def waiting_real_tickets(admin) -> int:
    """Non-[LOADTEST] PENDING tickets: this backend's worker claims those too."""
    rows = (admin.table("tickets").select("ticket_id,title")
            .is_("deleted_at", "null").eq("ai_routing_status", "PENDING").execute().data or [])
    return sum(not (r["title"] or "").startswith(PREFIX) for r in rows)


def ensure_accounts(admin, anon_factory) -> list[dict]:
    """Create or reuse loadtest-NN accounts; return signed-in clients."""
    accounts = []
    for n in range(1, ACCOUNTS + 1):
        email, password = f"loadtest-{n:02d}@caldwell.edu", secrets.token_urlsafe(24)
        assert ACCOUNT_RE.match(email)
        existing = admin.table("users").select("user_id").eq("email", email).execute().data
        if existing:
            user_id, reused = existing[0]["user_id"], True
            admin.auth.admin.update_user_by_id(user_id, {"password": password})
        else:
            created = admin.auth.admin.create_user({"email": email, "password": password, "email_confirm": True})
            user_id, reused = created.user.id, False
        client = anon_factory()
        client.auth.sign_in_with_password({"email": email, "password": password})
        accounts.append({"email": email, "user_id": user_id, "reused": reused, "client": client})
    return accounts


def start_backend(log_path: Path, env: dict) -> subprocess.Popen:
    child_env = {**os.environ, **{"OLLAMA_MODEL": MODEL, "SMTP_HOST": "", "AI_CLASSIFICATION_ENABLED": "true"}}
    log = log_path.open("w", encoding="utf-8")
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(PORT)],
                            cwd=BACKEND, env=child_env, stdout=log, stderr=subprocess.STDOUT)
    for _ in range(60):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/health", timeout=2):
                return proc
        except Exception:
            if proc.poll() is not None:
                raise SystemExit(f"Backend exited early; see {log_path}")
            time.sleep(1)
    proc.terminate()
    raise SystemExit(f"Backend did not become healthy in 60 s; see {log_path}")


def percentile(values: list[float], q: int) -> float:
    return statistics.quantiles(values, n=100, method="inclusive")[q - 1] if len(values) > 1 else values[0]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="plan, target and read-only checks; no writes")
    args = parser.parse_args()

    env = load_env()
    url = env.get("SUPABASE_URL", "")
    ref = re.sub(r"^https?://([^.]+)\..*$", r"\1", url) if url else "(none: backend/.env missing or has no SUPABASE_URL)"
    have_service = bool(env.get("SUPABASE_SERVICE_ROLE_KEY"))
    have_publishable = bool(env.get("SUPABASE_PUBLISHABLE_KEY"))
    texts = ticket_texts()

    print(f"Target Supabase project : {ref}")
    print(f"backend/.env keys       : publishable {'present' if have_publishable else 'MISSING'}, "
          f"service-role {'present' if have_service else 'MISSING'} (values not shown)")
    print(f"SMTP in backend/.env    : {'SET' if env.get('SMTP_HOST') else 'blank'}; this test forces SMTP_HOST blank in its own backend")
    print(f"Ollama has {MODEL}     : {ollama_has(MODEL)}")
    print(f"Backend packages        : {backend_deps()}")
    print(f"\nPlan: {ACCOUNTS} accounts loadtest-01..{ACCOUNTS:02d}@caldwell.edu; {TICKETS} tickets over ~{SPREAD_SECONDS} s "
          f"({TICKETS - len(UNRELATED)} variations of one problem + {len(UNRELATED)} unrelated), round-robin over the accounts;")
    print(f"backend on 127.0.0.1:{PORT} with OLLAMA_MODEL={MODEL}; poll every {POLL_SECONDS:.0f} s up to {TIMEOUT_SECONDS // 60} min; "
          f"then soft-delete the {PREFIX} tickets.")
    print("\nTickets:")
    for i, (title, body) in enumerate(texts, 1):
        print(f"  {i:2d}. {title}  |  {body}")

    admin = None
    if have_service and url and _importable("supabase"):
        from supabase import create_client
        admin = create_client(url, env["SUPABASE_SERVICE_ROLE_KEY"])
        print(f"\nRead-only check: non-{PREFIX} PENDING tickets the worker would also claim: {waiting_real_tickets(admin)} "
              "(blocking waived by the owner on 2026-11-30: all tickets in this database are tests)")
    else:
        print("\nRead-only database checks skipped (needs backend/.env with the service-role key and the supabase package).")

    if args.dry_run:
        print("\nDRY RUN: nothing was written.")
        return

    # ---------------- real run ----------------
    if admin is None or not have_publishable:
        raise SystemExit("Real run needs backend/.env with SUPABASE_URL, the publishable and the service-role key.")
    if ollama_has(MODEL) != "yes" or backend_deps() != "yes":
        raise SystemExit("Fix the Ollama model or backend packages first (see above).")

    from supabase import create_client
    run = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = RESULTS / run
    out.mkdir(parents=True)
    created = {"run": run, "target": ref, "accounts": [], "tickets": [], "soft_deleted": []}
    accounts = ensure_accounts(admin, lambda: create_client(url, env["SUPABASE_PUBLISHABLE_KEY"]))
    created["accounts"] = [{k: a[k] for k in ("email", "user_id", "reused")} for a in accounts]
    new_status = admin.table("statuses").select("status_id").eq("name", "NEW").single().execute().data["status_id"]

    backend = start_backend(out / "backend.log", env)
    rows, t0 = [], time.perf_counter()
    try:
        for i, (title, body) in enumerate(texts):
            delay = t0 + i * SPREAD_SECONDS / len(texts) - time.perf_counter()
            if delay > 0:
                time.sleep(delay)
            account = accounts[i % len(accounts)]
            row = {"title": title, "account": account["email"], "ticket_id": None, "error": ""}
            start = time.perf_counter()
            try:
                data = (account["client"].table("tickets").insert({
                    "reported_by": account["user_id"], "original_title": title, "original_text": body,
                    "title": title.strip(), "description": body.strip(), "issue_type_id": None,
                    "location_id": None, "status_id": new_status, "is_emergency": False,
                }).execute().data)
                row["ticket_id"] = data[0]["ticket_id"]
                created["tickets"].append({"ticket_id": row["ticket_id"], "title": title, "account": account["email"]})
            except Exception as error:
                row["error"] = f"{type(error).__name__}: {error}"
            row["create_seconds"] = time.perf_counter() - start
            row["created_at"] = time.perf_counter() - t0
            rows.append(row)
        created_span = time.perf_counter() - t0

        ids = [r["ticket_id"] for r in rows if r["ticket_id"]]
        first_seen = {}
        while ids and time.perf_counter() - t0 < TIMEOUT_SECONDS:
            tickets = admin.table("tickets").select("ticket_id,ai_routing_status").in_("ticket_id", ids).execute().data
            now = time.perf_counter() - t0
            state = {t["ticket_id"]: t["ai_routing_status"] for t in tickets}
            for tid, status in state.items():
                if status != "PENDING" and tid not in first_seen:
                    first_seen[tid] = now
            if len(state) == len(ids) and all(s != "PENDING" for s in state.values()):
                break
            time.sleep(POLL_SECONDS)
        drain = time.perf_counter() - t0
    finally:
        backend.terminate()
        backend.wait(timeout=30)

    # final state, recipients of notifications, cleanup
    final = {t["ticket_id"]: t for t in admin.table("tickets").select(
        "ticket_id,title,ai_routing_status,priority_id,department_id").in_("ticket_id", ids).execute().data} if ids else {}
    notes = admin.table("notifications").select("user_id,type").in_("ticket_id", ids).execute().data if ids else []
    test_users = {a["user_id"] for a in accounts}
    created["notifications"] = {
        "to_test_accounts": sum(n["user_id"] in test_users for n in notes),
        "to_other_users": sum(n["user_id"] not in test_users for n in notes),
        "types": sorted({n["type"] for n in notes}),
    }
    if ids:
        deleted = (admin.table("tickets").update({"deleted_at": datetime.now(timezone.utc).isoformat()})
                   # original_title, not title: the app's AI enrichment rewrites the display title.
                   .in_("ticket_id", ids).like("original_title", f"{PREFIX}%").execute().data)
        created["soft_deleted"] = sorted(d["ticket_id"] for d in deleted)

    for row in rows:
        tid = row["ticket_id"]
        row.update(routing_status=(final.get(tid) or {}).get("ai_routing_status", "NOT CREATED" if not tid else "?"),
                   seconds_to_status=(first_seen.get(tid) - row["created_at"]) if tid in first_seen else None)
    with (out / "tickets.csv").open("w", newline="", encoding="utf-8") as f:
        fields = ["ticket_id", "account", "title", "create_seconds", "seconds_to_status", "routing_status", "error"]
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    log_text = (out / "backend.log").read_text(encoding="utf-8", errors="replace")
    error_lines = [l for l in log_text.splitlines() if re.search(r"ERROR|Traceback|WARNING", l)]
    create_t = [r["create_seconds"] for r in rows if r["ticket_id"]]
    status_t = [r["seconds_to_status"] for r in rows if r["seconds_to_status"] is not None]
    counts = {s: sum(r["routing_status"] == s for r in rows) for s in sorted({r["routing_status"] for r in rows})}
    summary = [
        f"# Load test {run}", "",
        f"- Target: `{ref}`; model `{MODEL}`; {len(ids)}/{TICKETS} tickets created in {created_span:.1f} s "
        f"({sum(bool(r['error']) for r in rows)} create errors).",
        f"- Ticket creation per request: median {statistics.median(create_t):.2f} s, p90 {percentile(create_t, 90):.2f} s, "
        f"max {max(create_t):.2f} s." if create_t else "- No ticket was created.",
        f"- Time to ai_routing_status: median {statistics.median(status_t):.1f} s, p90 {percentile(status_t, 90):.1f} s, "
        f"max {max(status_t):.1f} s ({len(status_t)} of {len(ids)} reached one)." if status_t else "- No ticket got a routing status.",
        f"- Queue drained after {drain:.0f} s from the first create{'' if drain < TIMEOUT_SECONDS else ' (TIMED OUT)'}.",
        f"- Final routing status: {counts}.",
        "- Which worker classified each ticket is not recorded by this backend (no ticket_ai_jobs table).",
        f"- Worker/Ollama log lines with ERROR, WARNING or Traceback: {len(error_lines)} (see backend.log).",
        f"- Notifications created for these tickets: {created['notifications']}.",
        f"- Soft-deleted: {len(created['soft_deleted'])} {PREFIX} tickets.",
    ]
    (out / "summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    (out / "created.json").write_text(json.dumps(created, indent=1), encoding="utf-8")
    print("\n".join(summary))
    print(f"\nResults: {out}")


if __name__ == "__main__":
    main()
