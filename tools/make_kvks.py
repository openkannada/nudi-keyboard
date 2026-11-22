#!/usr/bin/env python3
"""Writes kannada_kgp/source/kannada_kgp.kvks, the on-screen keyboard for desktops.

    python3 tools/make_kvks.py
"""

from pathlib import Path
from xml.sax.saxutils import escape

from make_touch_layout import LOWER, UPPER

OUT = Path(__file__).resolve().parent.parent / "kannada_kgp" / "source" / "kannada_kgp.kvks"
DIGITS = {str(i): d for i, d in enumerate("೦೧೨೩೪೫೬೭೮೯")}
RALT = {"K_M": "◌ೳ", "K_O": "಄", "K_PERIOD": "।"}
RALT_SHIFT = {"K_PERIOD": "॥"}


def layer(shift, keys):
    lines = [f'    <layer shift="{shift}">']
    lines += [f'      <key vkey="{vk}">{escape(text)}</key>' for vk, text in keys.items()]
    lines.append("    </layer>")
    return lines


def main():
    lower = {f"K_{d}": t for d, t in DIGITS.items()} | {f"K_{c.upper()}": t for c, t in LOWER.items()}
    upper = {f"K_{c}": t for c, t in UPPER.items()}
    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        "<visualkeyboard>",
        "  <header>",
        "    <version>10.0</version>",
        "    <kbdname>kannada_kgp</kbdname>",
        "    <flags>",
        "      <displayunderlying/>",
        "      <usealtgr/>",
        "    </flags>",
        "  </header>",
        '  <encoding name="unicode" fontname="Noto Sans Kannada" fontsize="12">',
        *layer("", lower),
        *layer("S", upper),
        *layer("RA", RALT),
        *layer("SRA", RALT_SHIFT),
        "  </encoding>",
        "</visualkeyboard>",
    ]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
