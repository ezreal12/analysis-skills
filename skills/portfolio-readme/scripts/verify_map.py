#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Single gate for markmap sources: assemble (optional) -> structure/style -> ledger -> forbidden.

Stops at the first failing stage and exits 1. Use this instead of running the
scripts by hand so the order cannot be skipped.

Usage:
  python verify_map.py <map.md> [<map.md> ...]
  python verify_map.py --assemble <base.md> <out.md> <piece.md> [<piece.md> ...]

Options:
  --ledger <facts-ledger.md>   also run check_ledger.py against the maps
  --forbidden <forbidden.txt>  also run check_forbidden.py against the maps
  --expect-nodes N             fail when the assembled map has a different node count
  --expect-leaves N            fail when the assembled map has a different leaf count
"""
import argparse
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


check_style = _load("check_style", "check_style.py")


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def stats(path):
    code, out = run([sys.executable, str(HERE / "markmap_tree.py"), "stats", str(path)])
    if code != 0:
        return None, out
    line = [ln for ln in out.splitlines() if ln.strip().startswith("{")]
    if not line:
        return None, out
    return json.loads(line[-1]), out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("maps", nargs="*")
    ap.add_argument("--assemble", nargs="+", metavar="FILE")
    ap.add_argument("--ledger")
    ap.add_argument("--forbidden")
    ap.add_argument("--expect-nodes", type=int)
    ap.add_argument("--expect-leaves", type=int)
    a = ap.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    maps = [Path(m) for m in a.maps]
    failed = False

    if a.assemble:
        if len(a.assemble) < 3:
            print("FAIL: --assemble needs <base.md> <out.md> <piece.md> ...")
            return 1
        base, out, pieces = a.assemble[0], a.assemble[1], a.assemble[2:]
        print(f"[1/4] assemble -> {out}")
        code, text = run([sys.executable, str(HERE / "markmap_tree.py"), "assemble", base, *pieces, out])
        if code != 0:
            print(text.strip()[:2000])
            print("RESULT: FAIL (assemble)")
            return 1
        maps = [Path(out)] + maps
    if not maps:
        print("FAIL: no map given")
        return 1

    print("[2/4] structure and style")
    for m in maps:
        print(f"== {m}")
        check_style.MODE = "showcase"
        errors, warns, counts = check_style.check(str(m))
        for e in errors[:80]:
            print("ERROR", e)
        if len(errors) > 80:
            print(f"... {len(errors) - 80} more errors")
        print("counts:", ", ".join(f"{k}={v}" for k, v in counts.items() if k in (
            "자식 나열 줄", "자기 위치 안내", "구체 값 없는 잎", "확인 안 됨 잎",
            "자기 절만 인용한 잎", "상세 없는 노드", "잎 상세 3개 미만", "얇은 잎 인용",
            "근거 문구 없는 잎", "자식 1개 노드", "상세 안 1:1 연결")))
        print(f"Summary: {len(errors)} error(s), {len(warns)} warning(s)")
        if errors:
            failed = True

    print("[3/4] stats")
    for m in maps:
        s, text = stats(m)
        if s is None:
            print(text.strip()[:1000])
            failed = True
            continue
        print(f"== {m}: nodes={s['nodes']} leaves={s['leaves']} no_detail={s['nodes_without_detail']} "
              f"detail_under_2={s['nodes_detail_under_2_items']} chains={s['detail_one_child_links']} "
              f"one_child={s['one_child_nodes']} depth={s['max_depth']}")
        if s["nodes_without_detail"] or s["detail_one_child_links"] or s["one_child_nodes"]:
            failed = True
        if a.expect_nodes is not None and s["nodes"] != a.expect_nodes:
            print(f"FAIL: nodes {s['nodes']} != expected {a.expect_nodes}")
            failed = True
        if a.expect_leaves is not None and s["leaves"] != a.expect_leaves:
            print(f"FAIL: leaves {s['leaves']} != expected {a.expect_leaves}")
            failed = True

    if a.ledger:
        print("[4/4] ledger")
        code, text = run([sys.executable, str(HERE / "check_ledger.py"), a.ledger, *[str(m) for m in maps]])
        print(text.strip()[:3000])
        if code != 0:
            failed = True
    else:
        print("[4/4] ledger: skipped (no --ledger)")

    if a.forbidden:
        print("[5/4] forbidden")
        code, text = run([sys.executable, str(HERE / "check_forbidden.py"), a.forbidden, *[str(m) for m in maps]])
        print(text.strip()[:3000])
        if code != 0:
            failed = True

    print("RESULT:", "FAIL" if failed else "PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
