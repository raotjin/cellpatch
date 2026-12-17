import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import demo


class TestCLI(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        demo.build(self.root)

    def cli(self, *args, status=0):
        result = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).with_name("cellpatch.py").resolve()),
                *args,
            ],
            check=False,
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(result.returncode, status, result.stderr + result.stdout)
        if status == 2:
            self.assertNotIn("Traceback", result.stderr)
            return result.stderr
        return json.loads(result.stdout)

    def edit(self, fn):
        data = json.loads((self.root / "base.ipynb").read_text())
        fn(data["cells"])
        (self.root / "edit").write_text(json.dumps(data))

    def test_patch(self):
        data = self.cli("base.ipynb", "next.ipynb", "--patch", status=1)
        self.assertEqual(data["reordered"], 2)
        self.assertIn("+y = 1", str(data))
        self.assertNotIn("generated output", str(data))

    def test_insert_not_move(self):
        self.edit(lambda c: c.insert(0, {"cell_type": "raw", "source": "preface"}))
        data = self.cli("base.ipynb", "edit", status=1)
        self.assertEqual(data["reordered"], 0)
        self.assertNotIn("preface", str(data))

    def test_ignore(self):
        self.edit(lambda c: c[0].update(outputs=[], execution_count=5, source="x = 5"))
        self.assertEqual(self.cli("base.ipynb", "edit")["changes"], [])

    def test_duplicate(self):
        self.edit(lambda c: c.append(c[0]))
        self.cli("base.ipynb", "edit", status=2)

    def test_bad_arguments(self):
        self.cli(status=2)

    def test_without_ids(self):
        self.edit(lambda c: [x.pop("id") for x in c])
        other = self.root / "edited.ipynb"
        data = json.loads((self.root / "edit").read_text())
        data["cells"][0]["source"] = "changed"
        other.write_text(json.dumps(data))
        result = self.cli("edit", "edited.ipynb", status=1)
        self.assertEqual(
            [x["changes"] for x in result["changes"]], [["added"], ["removed"]]
        )
