# -*- coding: utf-8 -*-
"""Regression tests for prepare_mindmap_md.py and verify_mindmap_counts.py.

Run:
  python -m unittest discover -s skills/analysis-md-markmap/tests -v
"""
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PREPARE = ROOT / "scripts" / "prepare_mindmap_md.py"
VERIFY = ROOT / "scripts" / "verify_mindmap_counts.py"


def analysis(path):
    return f"""---
title: Sample analysis
description: sample
analysis_format: 2
target_root: "{path.parent.as_posix()}"
---

# Sample — analysis

Intro.

---

## 1. Entry — start

### File: `{path.as_posix()}` (10 lines)
**Role:** Entry point. It starts the program.

**Core — what you must know**

#### "main" (lines 1–5)

First paragraph explains the entry point.

Second paragraph explains why it exists.

Third paragraph explains how it is used.

#### "helper" (lines 6–9)

Helper paragraph one.

Helper paragraph two.

<details>
<summary>Details (lower priority — expand)</summary>

- **Constant (lines 1–1):** Internal constant kept as detail.
- **Second constant (lines 2–2):** Another internal constant.

</details>

---
"""


class MarkmapTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.source_file = self.root / "a.py"
        self.source_file.write_text("print(1)\n", encoding="utf-8")
        self.doc = self.root / "analysis.md"
        self.doc.write_text(analysis(self.source_file), encoding="utf-8")
        self.out = self.root / "map.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, script, *args):
        result = subprocess.run(
            [sys.executable, str(script), *[str(arg) for arg in args]],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        return result.returncode, (result.stdout or "") + (result.stderr or "")

    def test_converter_keeps_front_matter_fence(self):
        code, output = self.run_script(PREPARE, self.doc, self.out)
        self.assertEqual(code, 0, output)
        text = self.out.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"), text[:40])
        self.assertIn("title: Sample analysis", text.split("---")[1])
        self.assertNotIn("analysis_format", text.split("---")[1])

    def test_converter_emits_wrappers(self):
        self.run_script(PREPARE, self.doc, self.out)
        text = self.out.read_text(encoding="utf-8")
        self.assertIn("- Core — what you must know", text)
        self.assertIn("- Details (lower priority — expand)", text)
        self.assertIn("> - **Path**:", text)

    def test_counts_match(self):
        self.run_script(PREPARE, self.doc, self.out)
        code, output = self.run_script(VERIFY, self.doc, self.out)
        self.assertEqual(code, 0, output)
        self.assertIn("all counts match", output)

    def test_dropped_paragraph_is_caught(self):
        self.run_script(PREPARE, self.doc, self.out)
        lines = self.out.read_text(encoding="utf-8").split("\n")
        for index, line in enumerate(lines):
            if line.startswith("    - "):
                del lines[index]
                break
        self.out.write_text("\n".join(lines), encoding="utf-8")
        code, output = self.run_script(VERIFY, self.doc, self.out)
        self.assertEqual(code, 1, output)
        self.assertIn("MISMATCH", output)

    def test_extra_file_is_caught(self):
        self.run_script(PREPARE, self.doc, self.out)
        text = self.out.read_text(encoding="utf-8")
        text += "\n### File: extra.py (1 lines)\n> - **Path**: `x`\n- Core — what you must know\n  - one\n    - p\n"
        self.out.write_text(text, encoding="utf-8")
        code, output = self.run_script(VERIFY, self.doc, self.out)
        self.assertEqual(code, 1, output)
        self.assertIn("EXTRA", output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
