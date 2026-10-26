# -*- coding: utf-8 -*-
"""Regression tests for check_analysis_md.py (format v2).

Run:
  python -m unittest discover -s skills/analysis-md-writer/tests -v
"""
import pathlib
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CHECKER = ROOT / "scripts" / "check_analysis_md.py"


def document(path, root, *, version=True, paragraphs=3, extra_section=""):
    lines = ["---", "title: Sample analysis", "description: sample"]
    if version:
        lines.append("analysis_format: 2")
    lines.append(f'target_root: "{root.as_posix()}"')
    lines += [
        "---",
        "",
        "# Sample — analysis",
        "",
        "Intro paragraph.",
        "",
        "---",
        "",
        "## 1. Entry — start",
        "",
        f"### File: `{path.as_posix()}` (10 lines)",
        "**Role:** Entry point. All of it is core.",
        "",
        "**Core — what you must know**",
        "",
        '#### "main" (lines 1–5)',
        "",
    ]
    for index in range(paragraphs):
        lines += [f"Paragraph {index + 1} explains the item.", ""]
    lines += [
        "<details>",
        "<summary>Details (lower priority — expand)</summary>",
        "",
        "- **Constant (lines 1–1):** Internal constant kept as detail.",
        "",
        "</details>",
        "",
        "---",
    ]
    if extra_section:
        lines += ["", extra_section]
    return "\n".join(lines) + "\n"


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.target = self.root / "project"
        self.target.mkdir()
        self.file = self.target / "a.py"
        self.file.write_text("print(1)\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_checker(self, text, inventory=None):
        doc = self.root / "doc.md"
        doc.write_text(text, encoding="utf-8")
        args = [sys.executable, str(CHECKER), str(doc)]
        if inventory is not None:
            inv = self.root / "inventory.txt"
            inv.write_text(inventory, encoding="utf-8")
            args.append(str(inv))
        result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
        return result.returncode, (result.stdout or "") + (result.stderr or "")

    def test_valid_document_passes(self):
        code, output = self.run_checker(document(self.file, self.target))
        self.assertEqual(code, 0, output)
        self.assertIn("OK", output)

    def test_missing_format_version_fails(self):
        code, output = self.run_checker(document(self.file, self.target, version=False))
        self.assertEqual(code, 1)
        self.assertIn("analysis_format", output)

    def test_single_paragraph_fails(self):
        code, output = self.run_checker(document(self.file, self.target, paragraphs=1))
        self.assertEqual(code, 1)
        self.assertIn("needs 2 to 6", output)

    def test_inventory_count_mismatch_fails(self):
        inventory = f"{self.file}\n{self.target / 'b.py'}\n"
        code, output = self.run_checker(document(self.file, self.target), inventory=inventory)
        self.assertEqual(code, 1)
        self.assertIn("inventory has", output)

    def test_duplicate_section_fails(self):
        extra = textwrap.dedent(
            f"""\
            ### File: `{self.file.as_posix()}` (10 lines)
            **Role:** Duplicate. All of it is core.

            **Core — what you must know**

            #### "main again" (lines 1–5)

            One paragraph.

            Two paragraph.
            """
        )
        code, output = self.run_checker(document(self.file, self.target, extra_section=extra))
        self.assertEqual(code, 1)
        self.assertIn("duplicate section", output)

    def test_relative_path_fails(self):
        code, output = self.run_checker(document(pathlib.Path("relative/a.py"), self.target))
        self.assertEqual(code, 1)
        self.assertIn("not absolute", output)

    def test_path_outside_target_root_fails(self):
        other = pathlib.Path(tempfile.mkdtemp())
        try:
            second = other / "b.py"
            second.write_text("x = 1\n", encoding="utf-8")
            extra = textwrap.dedent(
                f"""\
                ### File: `{second.as_posix()}` (10 lines)
                **Role:** Other root. All of it is core.

                **Core — what you must know**

                #### "other" (lines 1–5)

                One paragraph.

                Two paragraph.
                """
            )
            code, output = self.run_checker(document(self.file, self.target, extra_section=extra))
            self.assertEqual(code, 1)
            self.assertIn("outside target_root", output)
        finally:
            for child in other.iterdir():
                child.unlink()
            other.rmdir()


if __name__ == "__main__":
    unittest.main(verbosity=2)
