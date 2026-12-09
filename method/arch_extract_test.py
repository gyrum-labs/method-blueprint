"""Regression checks for architecture extraction from Go module trees."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


EXTRACTOR = Path(__file__).resolve().with_name("arch-extract.py")


class TestArchitectureExtraction(unittest.TestCase):
    def test_internal_edges_routes_and_stable_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sources = {
                "go.mod": "module example.test/project\n",
                "apps/guildworld/main.go": (
                    'package main\nimport "example.test/project/composition"\n'
                ),
                "composition/wire.go": (
                    'package composition\n'
                    'import (\n    named "example.test/project/modules/world"\n)\n'
                    '/*\nimport "example.test/project/apps/guildworld"\n*/\n'
                ),
                "modules/world/z.go": "// Another world comment.\npackage world\n",
                "modules/world/a.go": "// Package world owns rooms.\npackage world\n",
                "apps/viewer/server.go": (
                    'package main\nimport /* reason */ _ "example.test/project/modules/world"\n'
                    "func routes() {\n"
                    '    mux.HandleFunc("/state//detail", state)\n'
                    '    mux.HandleFunc("POST /run", run)\n'
                    '    // mux.HandleFunc("/commented-line", old)\n'
                    '    /*\n    mux.HandleFunc("/commented-block", old)\n    */\n'
                    "}\n"
                ),
            }
            for name, source in sources.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(source)

            command = [sys.executable, str(EXTRACTOR), str(root)]
            markdown = subprocess.check_output(command, text=True)
            self.assertIn("composition --> modules_world", markdown)
            self.assertNotIn("composition --> apps_guildworld", markdown)
            self.assertIn("Package world owns rooms.", markdown)
            self.assertIn("| — | `/state//detail` | `apps/viewer` |", markdown)
            self.assertIn("| POST | `/run` | `apps/viewer` |", markdown)
            self.assertNotIn("/commented-", markdown)
            self.assertIn("routes: 2", markdown)
            self.assertIn("arch-check: 0 violation(s)", subprocess.check_output(
                command + ["--check"], text=True
            ))

            output = root / "architecture.md"
            subprocess.run(command + ["--out", str(output)], check=True)
            self.assertEqual(markdown, output.read_text())

            output = root / "architecture.json"
            subprocess.run(command + ["--json-out", str(output)], check=True)
            packages = {p["path"]: p for p in json.loads(output.read_text())["packages"]}
            self.assertEqual(packages["composition"]["imports"], ["modules/world"])
            self.assertEqual(packages["apps/viewer"]["imports"], ["modules/world"])
            self.assertEqual(packages["apps/viewer"]["route_count"], 2)


if __name__ == "__main__":
    unittest.main()
