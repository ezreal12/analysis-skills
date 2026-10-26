# -*- coding: utf-8 -*-
"""End-to-end check: analysis document -> markmap source -> structure map -> style gate.

Run:
  python -m unittest discover -s tests -v
"""
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
WRITER = ROOT / "skills" / "analysis-md-writer"
MARKMAP = ROOT / "skills" / "analysis-md-markmap"
PORTFOLIO = ROOT / "skills" / "portfolio-readme"

ANALYSIS = """---
title: Sample analysis
description: sample
analysis_format: 2
target_root: "{root}"
---

# Sample — analysis

Intro paragraph about the sample.

---

## 1. Entry — start

### File: `{file}` (10 lines)
**Role:** Entry point. All of it is core.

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

GUIDE = """---
title: Sample structure
description: sample structure guide
markmap:
  initialExpandLevel: 2
---

# Sample

## Module and file detail
<!-- portfolio-readme:module-detail -->
"""


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.source = self.project / "a.py"
        self.source.write_text("print(1)\\n", encoding="utf-8")
        for command in (
            ["git", "init", "-b", "main"],
            ["git", "add", "a.py"],
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-m", "init"],
        ):
            subprocess.run(command, cwd=self.project, capture_output=True, check=True)
        self.commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=self.project, capture_output=True, text=True, check=True
        ).stdout.strip()
        self.analysis = self.root / "analysis.md"
        self.analysis.write_text(
            ANALYSIS.format(root=self.project.as_posix(), file=self.source.as_posix()),
            encoding="utf-8",
        )
        self.detail = self.root / "detail.md"
        self.guide = self.root / "guide.md"
        self.guide.write_text(GUIDE, encoding="utf-8")
        self.out = self.root / "structure.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, *args):
        result = subprocess.run(
            [sys.executable, *[str(arg) for arg in args]],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        return result.returncode, (result.stdout or "") + (result.stderr or "")

    def test_pipeline_composes(self):
        code, output = self.run_script(WRITER / "scripts" / "check_analysis_md.py", self.analysis)
        self.assertEqual(code, 0, output)

        code, output = self.run_script(MARKMAP / "scripts" / "prepare_mindmap_md.py", self.analysis, self.detail)
        self.assertEqual(code, 0, output)

        code, output = self.run_script(MARKMAP / "scripts" / "verify_mindmap_counts.py", self.analysis, self.detail)
        self.assertEqual(code, 0, output)

        code, output = self.run_script(
            PORTFOLIO / "scripts" / "build_structure_map.py",
            "--guide", self.guide,
            "--detail", self.detail,
            "--source-root", self.project,
            "--repo-url", "https://github.com/example/sample",
            "--ref", self.commit,
            "--out", self.out,
        )
        self.assertEqual(code, 0, output)
        text = self.out.read_text(encoding="utf-8")
        self.assertIn("portfolio-readme:generated-start", text)
        self.assertIn("portfolio-readme:generated-end", text)

        code, output = self.run_script(
            PORTFOLIO / "scripts" / "check_style.py", self.out, "--mode", "public"
        )
        self.assertEqual(code, 0, output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
