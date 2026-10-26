# -*- coding: utf-8 -*-
"""Regression tests for the map shape and public-text rules in check_style.

Run:
  python -m unittest discover -s skills/portfolio-readme/tests -v
"""
import importlib.util
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_style", ROOT / "scripts" / "check_style.py")
CHECK_STYLE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK_STYLE)
import sys

sys.path.insert(0, str(ROOT / "scripts"))
from checks.style import check  # noqa: E402

FRONT = """---
title: Rule test
description: fake map for tests
markmap:
  initialExpandLevel: 2
---

# Rule test

## One section
- Parent
{internal}
  - Child A
{leaf_a}
  - Child B
{leaf_b}
"""

GOOD_INTERNAL = "  > - Groups: what this branch answers.\n  > - Key: two values must agree."
GOOD_A = (
    "    > - Meaning: child A, explained in two sentences.\n"
    "    > - Value: 3 items, each with a name.\n"
    '    > - Evidence: "Other section" section'
)
GOOD_B = (
    "    > - Meaning: child B, explained in two sentences.\n"
    "    > - Value: 4 items, each with a name.\n"
    '    > - Evidence: "Other section" section'
)


def run(md, mode="showcase", readme=False):
    import os
    import shutil
    folder = tempfile.mkdtemp()
    path = os.path.join(folder, "README.md" if readme else "map.md")
    try:
        pathlib.Path(path).write_text(md, encoding="utf-8")
        return check(path, mode)
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def has(errors, needle):
    return any(needle in error for error in errors)


class MapRuleTests(unittest.TestCase):
    def test_valid_map_has_no_errors(self):
        errors, _, _ = run(FRONT.format(internal=GOOD_INTERNAL, leaf_a=GOOD_A, leaf_b=GOOD_B))
        self.assertEqual(errors, [])

    def test_child_listing_is_error(self):
        md = FRONT.format(
            internal="  > - Groups: what this branch answers.\n  > - Below: child A, child B",
            leaf_a=GOOD_A,
            leaf_b=GOOD_B,
        )
        errors, _, counts = run(md)
        self.assertTrue(has(errors, "child-name"), errors)
        self.assertEqual(counts["child_list_lines"], 1)

    def test_navigation_reference_is_error(self):
        leaf = (
            "    > - Meaning: child A, explained in two sentences.\n"
            "    > - Value: 3 items, each with a name.\n"
            "    > - Map location: the other section"
        )
        errors, _, counts = run(FRONT.format(internal=GOOD_INTERNAL, leaf_a=leaf, leaf_b=GOOD_B))
        self.assertTrue(has(errors, "location-only"), errors)
        self.assertEqual(counts["navigation_only_refs"], 1)

    def test_leaf_without_concrete_value_is_error(self):
        leaf = (
            "    > - Meaning: this value is described only in words, at length.\n"
            "    > - Value: the shape is described without a real example.\n"
            '    > - Evidence: "Other section" section'
        )
        errors, _, counts = run(FRONT.format(internal=GOOD_INTERNAL, leaf_a=leaf, leaf_b=GOOD_B))
        self.assertTrue(has(errors, "concrete value"), errors)
        self.assertEqual(counts["leaves_without_concrete_value"], 1)

    def test_unverified_leaf_is_allowed_but_counted(self):
        leaf = (
            "    > - Meaning: the value of this behavior is not verified yet.\n"
            "    > - Value: Unverified.\n"
            '    > - Evidence: "Other section" section'
        )
        errors, _, counts = run(FRONT.format(internal=GOOD_INTERNAL, leaf_a=leaf, leaf_b=GOOD_B))
        self.assertFalse(has(errors, "concrete value"), errors)
        self.assertEqual(counts["unverified_leaves"], 1)

    def test_disguised_child_listing_is_error(self):
        internal = "  > - Groups: items below are grouped here.\n  > - Key: there are three branches."
        errors, _, counts = run(FRONT.format(internal=internal, leaf_a=GOOD_A, leaf_b=GOOD_B))
        self.assertTrue(has(errors, "disguised"), errors)
        self.assertEqual(counts["disguised_child_listing"], 1)

    def test_one_child_node_is_error(self):
        md = """---
title: One child
description: fake
---

# Test

## Section
- Parent
  > - Groups: the branch.
  > - Key: one child only.
  - Only child
    > - Meaning: leaf with three items, enough detail here.
    > - Value: 3 items.
    > - Evidence: "Section" section
"""
        errors, _, counts = run(md)
        self.assertTrue(has(errors, "one-child node"), errors)
        self.assertEqual(counts["one_child_nodes"], 1)

    def test_generated_region_is_exempt_from_node_rules(self):
        md = """---
title: Generated
description: fake
---

# Test

## Generated
<!-- portfolio-readme:generated-start -->
- Core — what you must know
  - item
    - only child
<!-- portfolio-readme:generated-end -->
"""
        errors, _, counts = run(md)
        self.assertEqual(errors, [])
        self.assertGreater(counts["generated_nodes"], 0)

    def test_authoring_note_is_error(self):
        md = "<!--\nAUTHORING NOTE — delete me\n-->\n" + FRONT.format(
            internal=GOOD_INTERNAL, leaf_a=GOOD_A, leaf_b=GOOD_B
        )
        errors, _, _ = run(md)
        self.assertTrue(has(errors, "authoring note"), errors)


class PublicTextTests(unittest.TestCase):
    def test_history_number_is_error(self):
        md = """# Project

## Context

The work took 12 commits and three weeks.
"""
        errors, _, _ = run(md, readme=True)
        self.assertTrue(has(errors, "history numbers"), errors)

    def test_reader_role_in_link_is_error(self):
        md = """# Project

## Maps

- [Interviewer perspective](https://example.com/process.html)
"""
        errors, _, _ = run(md, readme=True)
        self.assertTrue(has(errors, "reader role"), errors)

    def test_public_mode_allows_file_names(self):
        md = "# Project\n\n## Context\n\nThe parser reads `config.yaml` once.\n"
        showcase_errors, _, _ = run(md, "showcase", readme=True)
        public_errors, _, _ = run(md, "public", readme=True)
        self.assertTrue(has(showcase_errors, "file name"), showcase_errors)
        self.assertFalse(has(public_errors, "file name"), public_errors)


if __name__ == "__main__":
    unittest.main(verbosity=2)
