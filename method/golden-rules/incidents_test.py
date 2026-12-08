#!/usr/bin/env python3
"""Tests for the incident-ladder counter."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent


def run(records, extra=()):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "in.jsonl"
        f.write_text("".join(json.dumps(r) + "\n" for r in records))
        out = subprocess.run([sys.executable, str(HERE / "incidents.py"),
                              "--input", str(f), "--format", "json", *extra],
                             capture_output=True, text=True)
        if out.returncode != 0:
            raise AssertionError(f"exit {out.returncode}: {out.stderr}")
        return json.loads(out.stdout)


class TestIncidents(unittest.TestCase):
    def test_third_distinct_occurrence_is_mechanism_eligible(self):
        d = run([{"signature": "timeout:host-a", "id": f"job-{i}"} for i in (1, 2, 3)])
        row = d["signatures"][0]
        self.assertEqual((row["count"], row["stage"]), (3, "mechanism-eligible"))

    def test_duplicates_do_not_inflate_count(self):
        d = run([{"signature": "timeout:host-a", "id": "job-1"}] * 3)
        self.assertEqual((d["signatures"][0]["count"], d["signatures"][0]["stage"]), (1, "observe"))

    def test_second_occurrence_is_adapter_fix(self):
        d = run([{"kind": "stage-dwell", "status": "queued", "ticket_number": n} for n in (5, 9)])
        row = d["signatures"][0]
        self.assertEqual(row["signature"], "stage-dwell:queued")
        self.assertEqual((row["count"], row["stage"]), (2, "adapter-fix"))

    def test_window_expires_old_occurrences(self):
        d = run([
            {"signature": "s", "id": "old", "at": "2026-01-01T00:00:00Z"},
            {"signature": "s", "id": "new1", "at": "2026-12-06T00:00:00Z"},
            {"signature": "s", "id": "new2", "at": "2026-12-07T00:00:00Z"},
        ], extra=("--now", "2026-12-07T00:00:00Z", "--window-days", "90"))
        self.assertEqual(d["signatures"][0]["count"], 2)
        self.assertEqual(d["expired"], 1)


if __name__ == "__main__":
    unittest.main()


    def test_findings_envelope_unwrapped(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "in.json"
            f.write_text(json.dumps({"findings": [
                {"kind": "stage-dwell", "status": "queued", "ticket_number": 7},
                {"kind": "stage-dwell", "status": "queued", "ticket_number": 8}]}))
            out = subprocess.run([sys.executable, str(HERE / "incidents.py"),
                                  "--input", str(f), "--format", "json"],
                                 capture_output=True, text=True)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertEqual(json.loads(out.stdout)["signatures"][0]["count"], 2)

    def test_naive_timestamps_treated_as_utc(self):
        d = run([{"signature": "t:x", "id": f"j{i}", "at": "2026-01-01T00:00:00"} for i in (1, 2, 3)])
        self.assertEqual(d["signatures"][0]["count"], 3)
