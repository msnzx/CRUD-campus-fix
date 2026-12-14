"""Read the real issue types and priorities from the seed data in supabase/migrations/.

Nothing is hard-coded: the names come from the `insert into public.issue_types` and
`insert into public.priorities` statements, read in migration order. If a migration
updates or deletes rows in either table, this stops instead of guessing.
"""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MIGRATIONS = REPO / "supabase" / "migrations"

_INSERT = re.compile(r"insert\s+into\s+public\.(issue_types|priorities)\b(.*?);", re.I | re.S)
_CHANGE = re.compile(r"\b(update|delete\s+from|truncate)\s+(public\.)?(issue_types|priorities)\b", re.I)
_TUPLE = re.compile(r"\(\s*'((?:[^']|'')*)'\s*,\s*([^)]*)\)")


def _sql_files():
    files = sorted(MIGRATIONS.glob("*.sql"))
    if not files:
        raise SystemExit(f"No migrations found in {MIGRATIONS}")
    return files


_SEED_INSERT = re.compile(r"insert\s+into\s+public\.(departments|issue_types|priorities)\b(.*?);", re.I | re.S)
_GROUP = re.compile(r"\(([^()]*)\)")
_LITERAL = re.compile(r"\s*(?:'((?:[^']|'')*)'|(-?\d+))\s*(?:,|$)")


def _literals(group: str) -> list | None:
    """A parenthesised group made only of SQL literals -> their values; anything else -> None."""
    values, pos = [], 0
    while pos < len(group):
        m = _LITERAL.match(group, pos)
        if not m:
            return None
        values.append(m.group(1).replace("''", "'") if m.group(1) is not None else int(m.group(2)))
        pos = m.end()
    return values or None


def seed_rows() -> dict:
    """Departments, issue types and priorities as the seed migrations create them.

    IDs follow seed order (as identity columns assign them on a fresh database); a live
    database may number them differently, so map back to names, never compare IDs.
    """
    raw = {"departments": [], "issue_types": [], "priorities": []}
    for path in _sql_files():
        sql = re.sub(r"--[^\n]*", "", path.read_text(encoding="utf-8"))
        for table, body in _SEED_INSERT.findall(sql):
            raw[table] += [v for v in map(_literals, _GROUP.findall(body)) if v]
    departments = [{"department_id": i, "name": name, "description": description, "active": True}
                   for i, (name, description) in enumerate(raw["departments"], start=1)]
    dept_id = {d["name"]: d["department_id"] for d in departments}
    issue_types = [{"issue_type_id": i, "name": name, "description": description,
                    "default_department_id": dept_id[dept]}
                   for i, (name, description, dept) in enumerate(raw["issue_types"], start=1)]
    priorities = [{"priority_id": i, "name": name, "level": level}
                  for i, (name, level) in enumerate(raw["priorities"], start=1)]
    return {"departments": departments, "issue_types": issue_types, "priorities": priorities}


def load():
    """Return (issue_types, priorities): names in seed order; priorities as (name, level)."""
    issue_types, priorities = [], []
    for path in _sql_files():
        sql = re.sub(r"--[^\n]*", "", path.read_text(encoding="utf-8"))
        if _CHANGE.search(sql):
            raise SystemExit(f"{path.name} changes issue_types or priorities; check it by hand.")
        for table, body in _INSERT.findall(sql):
            for name, rest in _TUPLE.findall(body):
                name = name.replace("''", "'")
                if table == "issue_types":
                    issue_types.append(name)
                else:
                    priorities.append((name, int(rest.strip())))
    if not issue_types or not priorities:
        raise SystemExit("Could not find the issue_types or priorities seed data.")
    if len(set(issue_types)) != len(issue_types) or len({n for n, _ in priorities}) != len(priorities):
        raise SystemExit("Duplicate names in the seed data; check the migrations by hand.")
    return issue_types, sorted(priorities, key=lambda p: p[1])
