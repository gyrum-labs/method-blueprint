#!/usr/bin/env python3
"""Tests for the golden-rules checker: clean fixtures pass, each rule bites."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
CHECK = HERE / "check.py"


def run_checker(root, rules=None):
    cmd = [sys.executable, str(CHECK), "--root", str(root), "--format", "json"]
    if rules:
        cmd[2:2] = ["--rules", str(rules)]
    out = subprocess.run(cmd, capture_output=True, text=True)
    return out.returncode, json.loads(out.stdout)["findings"]


def write(root, rel, text):
    p = Path(root) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return p


class TestGoldenRules(unittest.TestCase):
    def test_clean_repo_passes(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "internal/domain/domain.go", 'package domain\nimport "fmt"\nvar _ = fmt.Sprint()\n')
            write(d, "internal/domain/domain_test.go", "package domain\nimport \"testing\"\nfunc TestX(t *testing.T) {}\n")
            code, findings = run_checker(d)
            self.assertEqual((code, findings), (0, []))

    def test_domain_purity_bites_on_http_import(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "internal/domain/domain.go", 'package domain\nimport "net/http"\nvar _ = http.MethodGet\n')
            write(d, "internal/domain/domain_test.go", "package domain\n")
            code, findings = run_checker(d)
            self.assertEqual(code, 1)
            self.assertTrue(any(f["rule"] == "GR1-domain-purity" for f in findings), findings)

    def test_complexity_budget_bites(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "internal/domain/domain.go", "package domain\n" + "// filler\n" * 50)
            write(d, "internal/domain/domain_test.go", "package domain\n")
            rules = write(d, "rules.json", json.dumps({"rules": [
                {"id": "GR3-complexity-budget", "type": "total_lines",
                 "path_glob": "**/domain/**/*.go", "max": 10}]}))
            code, findings = run_checker(d, rules)
            self.assertEqual(code, 1)
            self.assertTrue(any(f["rule"] == "GR3-complexity-budget" for f in findings), findings)

    def test_missing_domain_tests_bite(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "internal/domain/domain.go", "package domain\n")
            code, findings = run_checker(d)
            self.assertEqual(code, 1)
            self.assertTrue(any(f["rule"] == "GR6-domain-tests" for f in findings), findings)

    def test_one_store_bites_on_label_state(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "internal/domain/domain.go", 'package domain\nconst q = "train:queued"\n')
            write(d, "internal/domain/domain_test.go", "package domain\n")
            code, findings = run_checker(d)
            self.assertEqual(code, 1)
            self.assertTrue(any(f["rule"] == "GR2-one-store" for f in findings), findings)




    def test_file_size_bites(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "internal/bad/bad.go", "package bad\n" + "// filler\n" * 30)
            rules = write(d, "rules.json", json.dumps({"rules": [
                {"id": "GR4-file-size", "type": "max_file_lines",
                 "path_glob": "**/*.go", "max": 10}]}))
            code, findings = run_checker(d, rules)
            self.assertEqual(code, 1)
            self.assertTrue(any(f["rule"] == "GR4-file-size" for f in findings), findings)

    def test_publish_separation_bites(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "internal/adapters/runneragent/runner.go",
                  'package runneragent\nimport _ "example.com/githubchecks"\n')
            rules = write(d, "rules.json", json.dumps({"rules": [
                {"id": "GR5-publish-separation", "type": "forbidden_imports",
                 "path_glob": "**/runneragent/**/*.go", "imports": ["githubchecks"]}]}))
            code, findings = run_checker(d, rules)
            self.assertEqual(code, 1)
            self.assertTrue(any(f["rule"] == "GR5-publish-separation" for f in findings), findings)


    def test_empty_root_refused(self):
        with tempfile.TemporaryDirectory() as d:
            code, findings = run_checker(d)
            self.assertEqual(code, 1)
            self.assertTrue(any("vacuous" in f["message"] for f in findings), findings)

    def test_stub_test_file_does_not_satisfy_gr6(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "internal/domain/domain.go", "package domain\n")
            write(d, "internal/domain/domain_test.go", "package domain\n")
            code, findings = run_checker(d)
            self.assertEqual(code, 1)
            self.assertTrue(any(f["rule"] == "GR6-domain-tests" for f in findings), findings)

    def test_gr5_qualified_import_path_bites(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "internal/adapters/runneragent/runner.go",
                  'package runneragent\nimport _ "example.com/mod/adapters/githubchecks"\n')
            rules = write(d, "rules.json", json.dumps({"rules": [
                {"id": "GR5-publish-separation", "type": "forbidden_imports",
                 "path_glob": "**/runneragent/**/*.go", "imports": ["githubchecks"]}]}))
            code, findings = run_checker(d, rules)
            self.assertEqual(code, 1)
            self.assertTrue(any(f["rule"] == "GR5-publish-separation" for f in findings), findings)


if __name__ == "__main__":
    unittest.main()
