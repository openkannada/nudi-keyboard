#!/usr/bin/env python3
"""Removes each rule of the keyboard in turn and checks that the tests then fail.

    python3 tools/ablate.py [--touch]   (rules for touch keys need --touch, which is slow)
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "kannada_kgp" / "source"
KMC = os.environ.get("KMC", "kmc")


def is_rule(line):
    s = line.strip()
    return ">" in s and not s.startswith(("c ", "store(", "begin ", "group(")) and s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--touch", action="store_true")
    args = ap.parse_args()
    lines = (SOURCE / "kannada_kgp.kmn").read_text(encoding="utf-8").split("\n")
    survivors = []
    tested = 0
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "source"
        shutil.copytree(SOURCE, src)
        for i, line in enumerate(lines):
            if not is_rule(line):
                continue
            touch = "[T_" in line or "touch" in line
            if touch != args.touch:
                continue
            (src / "kannada_kgp.kmn").write_text("\n".join(lines[:i] + lines[i + 1:]), encoding="utf-8")
            build = Path(tmp) / "build"
            shutil.rmtree(build, ignore_errors=True)
            r = subprocess.run([*KMC.split(), "build", str(src / "kannada_kgp.kmn"), "--out-file", str(build / "kannada_kgp.kmx")],
                               capture_output=True, text=True, timeout=120)
            if r.returncode != 0:
                print(f"line {i + 1}: does not compile without it: {line.strip()}")
                continue
            env = dict(os.environ, KGP_KMX=str(build / "kannada_kgp.kmx"), KGP_JS=str(build / "kannada_kgp.js"))
            cmd = [sys.executable, str(ROOT / "tests" / "run_tests.py"), "--quiet"]
            cmd += ["--fuzz", "0", "--touch"] if touch else ["--fuzz", "20000"]
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=900, env=env)
                failed = "FAIL" in r.stdout or r.returncode != 0
            except subprocess.TimeoutExpired:
                failed = True
            tested += 1
            if not failed:
                survivors.append((i + 1, line.strip()))
                print(f"line {i + 1}: tests still pass without: {line.strip()}", flush=True)
    print(f"ablation: {tested} rules removed one at a time, {tested - len(survivors)} caught by a test")
    return 1 if survivors else 0


if __name__ == "__main__":
    sys.exit(main())
