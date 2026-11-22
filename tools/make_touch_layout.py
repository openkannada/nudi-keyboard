#!/usr/bin/env python3
"""Writes kannada_kgp/source/kannada_kgp.keyman-touch-layout.

Keys sit where KGP puts them on a desktop keyboard, labelled with what they type. A long
press offers the Shift letter and the rarer letters, so most text needs no layer change.
Every key goes through the keyboard's rules, so a vowel key types a sign after a consonant.

    python3 tools/make_touch_layout.py
"""

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "kannada_kgp" / "source" / "kannada_kgp.keyman-touch-layout"

LOWER = {
    "q": "ಟ", "w": "ಡ", "e": "ಎ", "r": "ರ", "t": "ತ", "y": "ಯ", "u": "ಉ", "i": "ಇ", "o": "ಒ", "p": "ಪ",
    "a": "ಅ", "s": "ಸ", "d": "ದ", "f": "◌್", "g": "ಗ", "h": "ಹ", "j": "ಜ", "k": "ಕ", "l": "ಲ",
    "z": "ಞ", "x": "ಷ", "c": "ಚ", "v": "ವ", "b": "ಬ", "n": "ನ", "m": "ಮ",
}
UPPER = {
    "Q": "ಠ", "W": "ಢ", "E": "ಏ", "R": "ಋ", "T": "ಥ", "Y": "ಐ", "U": "ಊ", "I": "ಈ", "O": "ಓ", "P": "ಫ",
    "A": "ಆ", "S": "ಶ", "D": "ಧ", "F": "ZWJ", "G": "ಘ", "H": "◌ಃ", "J": "ಝ", "K": "ಖ", "L": "ಳ",
    "Z": "ಙ", "X": "◌಼", "C": "ಛ", "V": "ಔ", "B": "ಭ", "N": "ಣ", "M": "◌ಂ",
}
TOUCH_ONLY = {
    "T_RRA": "ಱ", "T_LLLA": "ೞ", "T_QA": "ಕ಼", "T_KHHA": "ಖ಼", "T_GHHA": "ಗ಼", "T_ZA": "ಜ಼",
    "T_FA": "ಫ಼", "T_RRI": "ೠ", "T_LI": "ಌ", "T_LII": "ೡ", "T_NNA_POLLU": "ೝ",
    "T_AVAGRAHA": "ಽ", "T_CANDRABINDU": "◌ಁ", "T_SPACING_CANDRABINDU": "ಀ",
    "T_ANUSVARA_ABOVE": "◌ೳ", "T_JIHVAMULIYA": "ೱ", "T_UPADHMANIYA": "ೲ", "T_SIDDHAM": "಄",
    "T_NUKTA": "◌಼",
}
# Long press, by the letter on the key: KGP keys (a letter) or touch-only keys (T_...).
LONG_PRESS = {
    "q": "Q", "w": "W", "e": "E Y", "r": "T_RRA R", "t": "T", "u": "U R T_RRI T_LI T_LII",
    "i": "I", "o": "O V", "p": "P T_FA", "a": "A", "s": "S x T_AVAGRAHA", "d": "D", "f": "F",
    "g": "G Z T_GHHA", "h": "H T_JIHVAMULIYA T_UPADHMANIYA", "j": "J T_ZA z", "k": "K T_QA T_KHHA",
    "l": "L T_LLLA", "z": "Z", "c": "C", "b": "B", "n": "N T_NNA_POLLU",
    "m": "M T_CANDRABINDU T_SPACING_CANDRABINDU T_ANUSVARA_ABOVE",
    "R": "T_RRI T_LI T_LII", "S": "T_AVAGRAHA", "H": "T_JIHVAMULIYA T_UPADHMANIYA",
    "L": "T_LLLA", "N": "T_NNA_POLLU", "M": "T_CANDRABINDU T_SPACING_CANDRABINDU T_ANUSVARA_ABOVE",
    "X": "T_NUKTA", "K": "T_KHHA", "P": "T_FA", "J": "T_ZA", "G": "T_GHHA",
}
ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
DIGITS = "೧೨೩೪೫೬೭೮೯೦"


def letter_key(ch):
    key = {"id": "K_" + ch.upper(), "text": (LOWER | UPPER)[ch]}
    if ch.isupper():
        key["layer"] = "shift"
    return key


def touch_key(tid):
    # Without a layer, a long press on the Shift layer sends Shift, and the rule for the key does not match.
    return {"id": tid, "text": TOUCH_ONLY[tid], "layer": "default"}


def sub(name):
    return touch_key(name) if name.startswith("T_") else letter_key(name)


def key(ch):
    k = letter_key(ch)
    k.pop("layer", None)
    if ch in LONG_PRESS:
        k["sk"] = [sub(n) for n in LONG_PRESS[ch].split()]
    return k


PUNCTUATION = [
    {"id": "K_COMMA", "text": ","}, {"id": "K_SLASH", "text": "?", "layer": "shift"},
    {"id": "K_1", "text": "!", "layer": "shift"}, {"id": "U_0964", "text": "।"},
    {"id": "U_0965", "text": "॥"}, {"id": "K_QUOTE", "text": "'"},
    {"id": "K_QUOTE", "text": "\"", "layer": "shift"}, {"id": "K_COLON", "text": ":", "layer": "shift"},
    {"id": "K_COLON", "text": ";"}, {"id": "T_SIDDHAM", "text": "಄"},
]


def letter_layer(name, upper):
    rows = []
    for i, row in enumerate(ROWS):
        keys = [key(c.upper() if upper else c) for c in row]
        if i == 1:
            keys[0]["pad"] = "50"
        if i == 2:
            keys = [{"id": "K_SHIFT", "text": "*Shift*", "sp": "2" if upper else "1",
                     "nextlayer": "default" if upper else "shift", "width": "150"}] + keys
            keys.append({"id": "K_BKSP", "text": "*BkSp*", "sp": "1", "width": "150"})
        rows.append({"id": i + 1, "key": keys})
    rows.append({"id": 4, "key": [
        {"id": "K_NUMLOCK", "text": "*123*", "width": "150", "sp": "1", "nextlayer": "numeric"},
        {"id": "K_LOPT", "text": "*Menu*", "width": "120", "sp": "1"},
        {"id": "K_SPACE", "text": "", "width": "530", "sp": "0"},
        {"id": "K_PERIOD", "text": ".", "sk": PUNCTUATION},
        {"id": "K_ENTER", "text": "*Enter*", "width": "150", "sp": "1"},
    ]})
    return {"id": name, "row": rows}


def numeric_layer():
    digits = [{"id": f"K_{d}", "text": DIGITS[int(d) - 1 if d != "0" else 9],
               "sk": [{"id": f"T_ASCII_{d}", "text": d}]} for d in "1234567890"]
    return {"id": "numeric", "row": [
        {"id": 1, "key": digits},
        {"id": 2, "key": [
            {"id": "U_20B9", "text": "₹", "pad": "50", "sk": [{"id": "K_4", "layer": "shift", "text": "$"}]},
            {"id": "K_2", "layer": "shift", "text": "@"}, {"id": "K_3", "layer": "shift", "text": "#"},
            {"id": "K_5", "layer": "shift", "text": "%"}, {"id": "K_7", "layer": "shift", "text": "&"},
            {"id": "K_HYPHEN", "layer": "shift", "text": "_"}, {"id": "K_EQUAL", "text": "="},
            {"id": "K_BKSLASH", "layer": "shift", "text": "|"}, {"id": "K_BKSLASH", "text": "\\"},
        ]},
        {"id": 3, "key": [
            {"id": "K_LBRKT", "text": "[", "pad": "110", "sk": [{"id": "K_LBRKT", "text": "{", "layer": "shift"}]},
            {"id": "K_9", "layer": "shift", "text": "("}, {"id": "K_0", "layer": "shift", "text": ")"},
            {"id": "K_RBRKT", "text": "]", "sk": [{"id": "K_RBRKT", "text": "}", "layer": "shift"}]},
            {"id": "K_EQUAL", "layer": "shift", "text": "+"}, {"id": "K_HYPHEN", "text": "-"},
            {"id": "K_8", "layer": "shift", "text": "*"}, {"id": "K_SLASH", "text": "/"},
            {"id": "K_BKSP", "text": "*BkSp*", "width": "100", "sp": "1"},
        ]},
        {"id": 4, "key": [
            {"id": "K_LOWER", "text": "*abc*", "width": "150", "sp": "1", "nextlayer": "default"},
            {"id": "K_LOPT", "text": "*Menu*", "width": "120", "sp": "1"},
            {"id": "K_SPACE", "text": "", "width": "530", "sp": "0"},
            {"id": "K_PERIOD", "text": ".", "sk": PUNCTUATION},
            {"id": "K_ENTER", "text": "*Enter*", "width": "150", "sp": "1"},
        ]},
    ]}


def main():
    phone = {
        "font": "Noto Sans Kannada",
        "fontsize": "1.1em",
        "displayUnderlying": True,
        "layer": [letter_layer("default", False), letter_layer("shift", True), numeric_layer()],
    }
    OUT.write_text(json.dumps({"phone": phone, "tablet": phone}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
