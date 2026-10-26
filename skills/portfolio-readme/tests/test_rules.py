# -*- coding: utf-8 -*-
"""Regression tests for the map rules in check_style.py.

Run:  python -m unittest discover -s skills/portfolio-readme/tests -v

Rules covered:
A. no child-name listing (`> - 아래:`)
B. no navigation-only reference (`지도 위치:`, `같은 절 안의`, `「X」 절 안의 'Y' 항목`)
C. every leaf has a concrete value (digit, code, quoted value, link) or says 확인 안 됨
E. 묶음/핵심 must not disguise a child listing ("아래 항목", "갈래로 묶는다", "A부터 B까지 N갈래")
"""
import importlib.util
import os
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("check_style", ROOT / "scripts" / "check_style.py")
cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cs)

FM = """---
title: 규칙 시험
description: 규칙 시험용 가짜 지도
---

# 규칙 시험

## 절 하나
- 부모
{internal}
  - 자식 가
{leaf_a}
  - 자식 나
{leaf_b}
"""

GOOD_INTERNAL = "  > - 묶음: 이 가지는 무엇을 답하는가.\n  > - 핵심: 두 값이 서로 맞는지가 중요하다."
GOOD_A = ("    > - 뜻: 자식 가가 무엇을 뜻하는지 두 문장으로 설명한다.\n"
          "    > - 값: 가 값은 3개 항목이고 각 항목은 이름을 가진다.\n"
          "    > - 근거: 「다른 절」 절")
GOOD_B = ("    > - 뜻: 자식 나가 무엇을 뜻하는지 두 문장으로 설명한다.\n"
          "    > - 값: 나 값은 4개 항목이고 각 항목은 이름을 가진다.\n"
          "    > - 근거: 「다른 절」 절")


def run(md):
    path = None
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
            path = f.name
            f.write(md)
        cs.MODE = "showcase"
        return cs.check(path)
    finally:
        if path and os.path.exists(path):
            os.unlink(path)


def has(errors, needle):
    return any(needle in e for e in errors)


class RuleTests(unittest.TestCase):
    def test_A_child_listing_is_error(self):
        md = FM.format(internal="  > - 묶음: 이 가지는 무엇을 답하는가.\n  > - 아래: 자식 가, 자식 나",
                       leaf_a=GOOD_A, leaf_b=GOOD_B)
        errors, _, counts = run(md)
        self.assertTrue(has(errors, "child"), errors)
        self.assertEqual(counts["자식 나열 줄"], 1)

    def test_B_navigation_reference_is_error(self):
        nav = ("    > - 뜻: 가의 뜻을 두 문장으로 설명한다.\n"
               "    > - 값: 3개 항목이다.\n"
               "    > - 지도 위치: 「다른 절」 절의 가 갈래")
        md = FM.format(internal=GOOD_INTERNAL, leaf_a=nav, leaf_b=GOOD_B)
        errors, _, counts = run(md)
        self.assertTrue(has(errors, "navigation"), errors)
        self.assertEqual(counts["자기 위치 안내"], 1)

    def test_C_leaf_without_concrete_value_is_error(self):
        plain = ("    > - 뜻: 이 값이 무엇을 뜻하는지 문장으로만 길게 설명한다.\n"
                 "    > - 값: 값의 모양을 말로만 설명하고 실제 예시는 쓰지 않는다.\n"
                 "    > - 근거: 「다른 절」 절")
        md = FM.format(internal=GOOD_INTERNAL, leaf_a=plain, leaf_b=GOOD_B)
        errors, _, counts = run(md)
        self.assertTrue(has(errors, "concrete"), errors)
        self.assertEqual(counts["구체 값 없는 잎"], 1)

    def test_C_unverified_leaf_is_allowed_but_counted(self):
        unv = ("    > - 뜻: 이 동작의 값은 아직 확인하지 못했다.\n"
               "    > - 값: 값은 확인 안 됨.\n"
               "    > - 근거: 「다른 절」 절")
        md = FM.format(internal=GOOD_INTERNAL, leaf_a=unv, leaf_b=GOOD_B)
        errors, _, counts = run(md)
        self.assertFalse(has(errors, "concrete"), errors)
        self.assertEqual(counts["확인 안 됨 잎"], 1)

    def test_E_disguised_child_listing_is_error(self):
        mixed = "  > - 묶음: 자식 가 아래 항목을 한데 모은다.\n  > - 핵심: 3개가 있다."
        md = FM.format(internal=mixed, leaf_a=GOOD_A, leaf_b=GOOD_B)
        errors, _, counts = run(md)
        self.assertTrue(has(errors, "disguised"), errors)
        self.assertEqual(counts["위장 나열 줄"], 1)

    def test_valid_map_has_no_errors(self):
        md = FM.format(internal=GOOD_INTERNAL, leaf_a=GOOD_A, leaf_b=GOOD_B)
        errors, warns, _ = run(md)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
