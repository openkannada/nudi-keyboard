#!/usr/bin/env python3
"""Tests the KGP keyboard in Keyman Core.

1. cases.tsv: hand-written key sequences and the text they must type.
2. Parity: every 1 and 2 key sequence over the KGP keys, 3 key sequences over the keys
   with rules that look back, and seeded random sequences, through jquery.ime's KGP rules.
   Keyman must type kannadi normalize of what jquery.ime types, except where jquery.ime
   types a Latin X (the keyboard's added variants) or a Latin f (an f its rules cannot
   see, after a joiner or beyond its 2-character window).
3. Normalization: kannadi normalize leaves every output of 1 and 2 unchanged.
4. Round trip (with --words FILE): words encoded as KGP keys type back the same word.
5. KeymanWeb (with --keymanweb N): the cases and N parity sequences type the same text in
   KeymanWeb as in Keyman Core.
6. Touch (with --touch): touch-cases.tsv tapped on the phone layout in KeymanWeb.

    python3 tests/run_tests.py [--words words.tsv] [--fuzz 20000] [--keymanweb 2000] [--touch]

KGP_CORE and KANNADI name the kgp_core driver and the kannadi binary when they are not on PATH.
"""

import argparse
import random
import subprocess
import sys
import unicodedata
from collections import Counter

import kgp

KEYS = list(dict.fromkeys(kgp.CONS_KEYS + kgp.VOWEL_KEYS + "afFXMH0123456789\\ .,"))
CONTEXT_KEYS = list("kjrsLPKgnRAaifFXMH \\1")


def unescape(s):
    return s.encode("ascii", "backslashreplace").decode("unicode_escape") if "\\u" in s else s


def show(s):
    return "".join(c if c.isprintable() and unicodedata.category(c) != "Cf" else f"<{ord(c):04X}>" for c in s)


def load_cases(path):
    cases = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        keys, expected, note = line.split("\t")
        cases.append((keys, unescape(expected), note))
    return cases


def sequences(fuzz, seed=20261122):
    seqs = list(KEYS)
    seqs += [a + b for a in KEYS for b in KEYS]
    seqs += [a + b + c for a in CONTEXT_KEYS for b in CONTEXT_KEYS for c in CONTEXT_KEYS]
    rng = random.Random(seed)
    weights = [4 if k in "fFXrMkj" else 1 for k in KEYS]
    for _ in range(fuzz):
        seqs.append("".join(rng.choices(KEYS, weights, k=rng.randint(2, 12))))
    return list(dict.fromkeys(s for s in seqs if not s.endswith("\\")))


def before_unhandled(seq):
    """The keys typed before the key that an X or f modifies, the part jquery.ime handles too."""
    i = min((seq.index(c) for c in "Xf" if c in seq), default=len(seq))
    return seq[: max(i - 1, 0)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words")
    ap.add_argument("--fuzz", type=int, default=20000)
    ap.add_argument("--keymanweb", type=int, default=0)
    ap.add_argument("--touch", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    failures = 0

    cases = load_cases(kgp.ROOT / "tests" / "cases.tsv")
    got = kgp.keyman_core([k for k, _, _ in cases])
    bad = [(k, e, g, n) for (k, e, n), g in zip(cases, got) if g != e]
    for k, e, g, n in bad:
        print(f"case {k!r} ({n}): expected {show(e)}, got {show(g)}")
    print(f"cases: {len(cases) - len(bad)}/{len(cases)} pass")
    failures += len(bad)

    seqs = sequences(args.fuzz)
    ours = kgp.keyman_core(seqs)
    for name, rules in kgp.JQUERY_RULES.items():
        theirs = kgp.normalize(kgp.jquery_ime(seqs, rules))
        kinds = Counter()
        examples = {}
        for s, o, t in zip(seqs, ours, theirs):
            if o == t:
                kinds["same"] += 1
                continue
            if "X" in t and t.count("X") > o.count("X"):
                kind = "added variant (jquery.ime types Latin X)"
            elif t.count("f") > o.count("f"):
                kind = "no jquery.ime rule (it types Latin f)"
            else:
                kind = "differs"
            kinds[kind] += 1
            examples.setdefault(kind, []).append((s, o, t))
        # Where jquery.ime leaves a Latin X or f, the keys typed before the key ahead of it must still agree.
        exempt = [s for k, ex in examples.items() if k != "differs" for s, _, _ in ex]
        prefixes = sorted({p for p in (before_unhandled(s) for s in exempt) if p})
        if prefixes:
            ours_p = kgp.keyman_core(prefixes)
            theirs_p = kgp.normalize(kgp.jquery_ime(prefixes, rules))
            early = [(s, o, t) for s, o, t in zip(prefixes, ours_p, theirs_p) if o != t]
            kinds["differs before an X or f"] += len(early)
            examples["differs before an X or f"] = early
        print(f"parity with {name}: {len(seqs)} sequences, " + ", ".join(f"{v} {k}" for k, v in kinds.most_common()))
        for kind, ex in examples.items():
            for s, o, t in ex[: (3 if args.quiet else 12)]:
                print(f"  {kind}: {s!r}: keyman {show(o)}, jquery.ime {show(t)}")
        if "#876" in name:
            failures += kinds["differs"] + kinds["differs before an X or f"]

    outputs = got + ours
    normalized = kgp.normalize(outputs)
    changed = [(o, n) for o, n in zip(outputs, normalized) if o != n]
    for o, n in changed[:20]:
        print(f"  not normalized: {show(o)} -> {show(n)}")
    print(f"normalization: {len(outputs) - len(changed)}/{len(outputs)} outputs unchanged by kannadi normalize")
    failures += len(changed)

    if args.words:
        words = []
        for line in open(args.words, encoding="utf-8"):
            if line.startswith("#"):
                continue
            words.append(line.split("\t")[0].strip())
        words = [w for w in dict.fromkeys(words) if w]
        canonical = kgp.normalize(words)
        pairs = [(w, kgp.encode(w)) for w, c in zip(words, canonical) if w == c]
        typable = [(w, k) for w, k in pairs if k is not None]
        typed = kgp.keyman_core([k for _, k in typable])
        miss = [(w, k, t) for (w, k), t in zip(typable, typed) if t != w]
        for w, k, t in miss[:20]:
            print(f"  round trip {show(w)} via {k!r}: got {show(t)}")
        print(f"round trip: {len(words)} words, {len(pairs)} already canonical, {len(typable)} typable, "
              f"{len(typable) - len(miss)} typed back exactly")
        failures += len(miss)

    if args.keymanweb:
        rng = random.Random(7)
        sample = [k for k, _, _ in cases] + rng.sample(seqs, min(args.keymanweb, len(seqs)))
        expected = kgp.keyman_core(sample)
        web = kgp.keymanweb(sample)
        diff = [(s, e, w) for s, e, w in zip(sample, expected, web) if e != w]
        for s, e, w in diff[:20]:
            print(f"  keymanweb {s!r}: core {show(e)}, keymanweb {show(w)}")
        print(f"keymanweb: {len(sample) - len(diff)}/{len(sample)} sequences type the same as Keyman Core")
        failures += len(diff)

    if args.touch:
        with open(kgp.ROOT / "tests" / "touch-cases.tsv", encoding="utf-8") as f:
            r = subprocess.run(["node", str(kgp.ROOT / "tests" / "keymanweb" / "touch.mjs"),
                                str(kgp.JS)], stdin=f, timeout=900)
        failures += r.returncode != 0

    print("FAIL" if failures else "PASS")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
