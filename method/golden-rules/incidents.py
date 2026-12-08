#!/usr/bin/env python3
"""Incident-ladder counter: how we know it was the third time.

The keeping-it-skinny rules (warp-queue/docs/warp-actions-architecture.md §9) say a
mechanism earns its place in the domain only at the third occurrence.
This tool is the evidence counter for that claim: it groups occurrence
records by signature, dedupes by occurrence ID, applies a time window,
and reports the ladder stage per signature:

  count 1  -> observe (finding/runbook only)
  count 2  -> adapter-fix (targeted fix at the edge)
  count >=3 -> mechanism-eligible (a structural mechanism may be added)

Input records (JSON array or JSONL), each with:
  signature   optional; else derived as "<kind>:<status>"
  id          occurrence identity (ticket/job number or ID); duplicates
              of the same occurrence never inflate the count
  at          optional RFC3339 timestamp; records without one never expire

Core records carry `signature`/`id`/`at`. Named adapters map instance
shapes onto the core: `warp_findings_record` (findings envelope items)
and `audit_event_record` (audit events). See README for precedence.

Usage:
  python3 incidents.py --input findings.json [--input audit.jsonl]
                       [--window-days 90] [--now 2026-12-07T00:00:00Z]
                       [--format text|json]
Exit 0 on success (this is a reporting tool; gate integration can treat
mechanism-eligible signatures without an ADR as findings).
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


def parse_time(s):
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)  # naive = UTC


def warp_findings_record(rec):
    """Warp findings shape -> core fields (kind/status/ticket_number)."""
    return {"signature": rec.get("signature"), "kind": rec.get("kind", ""),
            "status": rec.get("status", ""), "id": rec.get("ticket_number"),
            "at": rec.get("at")}


def audit_event_record(rec):
    """Audit-event shape -> core fields (signature/job_id/at)."""
    return {"signature": rec.get("signature"), "kind": rec.get("kind", ""),
            "status": rec.get("status", ""), "id": rec.get("job_id"),
            "at": rec.get("at")}


ADAPTERS = (warp_findings_record, audit_event_record)


def normalise(rec, index):
    # Shape-dispatch to named adapters; core records pass through.
    if "ticket_number" in rec:
        core = warp_findings_record(rec)
    elif "job_id" in rec:
        core = audit_event_record(rec)
    else:
        core = {"signature": rec.get("signature"), "kind": rec.get("kind", ""),
                "status": rec.get("status", ""), "id": rec.get("id"),
                "at": rec.get("at")}
    kind = core.get("kind", "")
    status = core.get("status", "")
    signature = core.get("signature") or (f"{kind}:{status}".strip(":") if kind else "")
    if not signature:
        raise ValueError(f"record {index}: no signature or kind")
    oid = core.get("id")
    at = core.get("at")
    if oid is None and at:
        oid = f"{signature}@{at}"  # timestamped records dedupe by signature+time
    if oid is None:
        raise ValueError(f"record {index}: no occurrence id (id/ticket_number/job_id) and no timestamp")
    return signature, str(oid), (parse_time(at) if at else None)


def load_records(paths):
    records = []
    for path in paths:
        text = Path(path).read_text()
        stripped = text.strip()
        if stripped.startswith("["):
            items = json.loads(stripped)
        elif stripped.startswith("{"):
            try:
                doc = json.loads(stripped)
            except json.JSONDecodeError:
                doc = None  # JSONL with several object lines — handled below
            items = doc["findings"] if isinstance(doc, dict) and "findings" in doc else ([doc] if doc else [json.loads(line) for line in stripped.splitlines() if line.strip()])
        else:
            items = [json.loads(line) for line in stripped.splitlines() if line.strip()]
        for i, rec in enumerate(items):
            records.append(normalise(rec, i))
    return records


def count(records, window_days, now):
    groups = {}
    expired = 0
    for signature, oid, at in records:
        if at is not None and now is not None and (now - at) > timedelta(days=window_days):
            expired += 1
            continue
        groups.setdefault(signature, set()).add(oid)
    rows = []
    for signature in sorted(groups):
        n = len(groups[signature])
        stage = "mechanism-eligible" if n >= 3 else ("adapter-fix" if n == 2 else "observe")
        rows.append({"signature": signature, "count": n, "stage": stage,
                     "occurrences": sorted(groups[signature])})
    rows.sort(key=lambda r: (-r["count"], r["signature"]))
    return rows, expired


def main(argv):
    inputs, window_days, now_s, fmt = [], 90, None, "text"
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--input":
            inputs.append(argv[i + 1]); i += 2
        elif a == "--window-days":
            window_days = int(argv[i + 1]); i += 2
        elif a == "--now":
            now_s = argv[i + 1]; i += 2
        elif a == "--format":
            fmt = argv[i + 1]; i += 2
        else:
            print(f"unknown argument: {a}", file=sys.stderr)
            return 2
    if not inputs:
        print("at least one --input is required", file=sys.stderr)
        return 2
    try:
        records = load_records(inputs)
    except (ValueError, KeyError) as e:
        print(f"incidents: {e}", file=sys.stderr)
        return 2
    if now_s:
        now = parse_time(now_s)
    else:
        stamps = [at for _, _, at in records if at is not None]
        now = max(stamps) if stamps else datetime.now(timezone.utc)
    rows, expired = count(records, window_days, now)
    if fmt == "json":
        print(json.dumps({"now": now.isoformat(), "window_days": window_days,
                          "expired": expired, "signatures": rows}, indent=2))
    else:
        for r in rows:
            print(f"{r['signature']} count={r['count']} stage={r['stage']} ids={','.join(r['occurrences'])}")
        if expired:
            print(f"expired (outside {window_days}d window): {expired}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
