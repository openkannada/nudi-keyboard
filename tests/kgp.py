"""Shared helpers for the KGP keyboard tests: the engines, the normalizer and an encoder
from Kannada text to KGP keystrokes."""

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEYBOARD = ROOT / "kannada_kgp"
KMX = Path(os.environ.get("KGP_KMX", KEYBOARD / "build" / "kannada_kgp.kmx"))
JS = Path(os.environ.get("KGP_JS", KEYBOARD / "build" / "kannada_kgp.js"))
JQUERY_RULES = {
    "jquery.ime master 4853ee4": ROOT / "tests" / "jquery-ime" / "rules" / "kn-kgp.4853ee4.js",
    "jquery.ime #876 f10e7e1": ROOT / "tests" / "jquery-ime" / "rules" / "kn-kgp.pr876-f10e7e1.js",
}

CONS_KEYS = "kKgGZcCjJzqQwWNtTdDnpPbBmyrlvSxshL"
CONS = "ಕಖಗಘಙಚಛಜಝಞಟಠಡಢಣತಥದಧನಪಫಬಭಮಯರಲವಶಷಸಹಳ"
VOWEL_KEYS = "AiIuUReEYoOV"
VOWELS = "ಆಇಈಉಊಋಎಏಐಒಓಔ"
SIGNS = "ಾಿೀುೂೃೆೇೈೊೋೌ"
DIGITS = "೦೧೨೩೪೫೬೭೮೯"
VIRAMA, NUKTA, ZWNJ, ZWJ = "್", "಼", "‌", "‍"
ALL_CONS = CONS + "ಱೞ"

# Letters and signs typed as a base key followed by X, once or more.
X_FORMS = {
    "ಽ": "sX", "ಱ": "rX", "ೞ": "LX", "ೠ": "RX", "ಌ": "RXX", "ೡ": "RXXX",
    "ಁ": "MX", "ಀ": "MXX", "ೱ": "HX", "ೲ": "HXX",
    "ಸ಼": "sXX",
}
NUKTA_BASE = "ಕಖಗಘಙಚಛಜಝಞಟಠಡಢಣತಥದಧನಪಫಬಭಮಯಲವಶಷಹ"
for _c in NUKTA_BASE:
    X_FORMS[_c + NUKTA] = CONS_KEYS[CONS.index(_c)] + "X"
X_SIGNS = {"ೄ": "RX", "ೢ": "RXX", "ೣ": "RXXX"}
RALT = {"ೳ": "[RALT K_M]", "಄": "[RALT K_O]", "।": "[RALT K_PERIOD]", "॥": "[RALT SHIFT K_PERIOD]"}
ESCAPABLE = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ>_~.0123456789")
PASSTHROUGH = set(" ,;:!?'\"()-/")


def tool(name, default):
    return os.environ.get(name, str(default))


def run_lines(cmd, lines):
    data = "".join(line + "\n" for line in lines)
    out = subprocess.run(cmd, input=data, capture_output=True, text=True, check=True, timeout=600)
    result = out.stdout.split("\n")
    assert result[-1] == "" and len(result) == len(lines) + 1, (cmd, len(result), len(lines))
    return result[:-1]


def keyman_core(sequences, kmx=KMX):
    """Types each sequence through Keyman Core (Windows, macOS and Linux)."""
    return run_lines([tool("KGP_CORE", "kgp_core"), str(kmx)], sequences)


def keymanweb(sequences, js=JS):
    """Types each sequence through KeymanWeb (Android, iOS and the web) in headless Chromium."""
    return run_lines(["node", str(ROOT / "tests" / "keymanweb" / "run.mjs"), str(js)], sequences)


def jquery_ime(sequences, rules):
    return run_lines(["node", str(ROOT / "tests" / "jquery-ime" / "run.mjs"), str(rules)], sequences)


def normalize(texts):
    """kannadi normalize, canonical form, one text per line."""
    assert not any("\n" in t for t in texts)
    return run_lines([tool("KANNADI", "kannadi"), "normalize"], texts)


def encode(text):
    """KGP keystrokes that type `text`, or None when the keyboard cannot type it."""
    keys = []
    i = 0
    prev = None  # "cons", "virama", "other" or None
    while i < len(text):
        c = text[i]
        two = text[i:i + 2]
        if two in X_FORMS and len(two) == 2:
            if prev == "virama-zwnj":
                keys.append("f")
            keys.append(X_FORMS[two])
            i += 2
            prev = "cons"
            continue
        if c in CONS:
            if prev == "virama-zwnj":
                keys.append("f")
            keys.append(CONS_KEYS[CONS.index(c)])
            prev = "cons"
        elif c in "ಱೞ":
            if prev == "virama-zwnj":
                keys.append("f")
            keys.append(X_FORMS[c])
            prev = "cons"
        elif c == "ಽ":
            keys.append("sX")
            prev = "other"
        elif c in SIGNS:
            if prev != "cons":
                return None
            keys.append(VOWEL_KEYS[SIGNS.index(c)])
            prev = "other"
        elif c in X_SIGNS:
            if prev != "cons":
                return None
            keys.append(X_SIGNS[c])
            prev = "other"
        elif c == VIRAMA:
            if prev not in ("cons", "a"):
                return None
            keys.append("f")
            prev = "virama"
        elif c == ZWNJ:
            if prev != "virama" or i + 1 >= len(text) or text[i + 1] not in ALL_CONS + "ಕ":
                return None
            prev = "virama-zwnj"
        elif c == ZWJ:
            # ರ + ZWJ + virama, the non-reph ra
            if text[i - 1:i] != "ರ" or text[i + 1:i + 2] != VIRAMA or prev != "cons":
                return None
            keys[-1] = "rF"
            i += 2
            prev = "virama"
            continue
        elif c == "ಅ":
            keys.append("a")
            prev = "a"
        elif c in VOWELS:
            # F after a consonant stops the vowel key from typing a sign
            if prev == "cons":
                keys.append("F")
            keys.append(VOWEL_KEYS[VOWELS.index(c)])
            prev = "a" if c == "ಆ" else "other"
        elif c == "ೝ":
            keys.append("nfX")
            prev = "other"
        elif c in X_FORMS:
            if c in "ಌೡೠ" and prev == "cons":
                keys.append("F")
            keys.append(X_FORMS[c])
            prev = "other"
        elif c == "ಂ":
            keys.append("M")
            prev = "other"
        elif c == "ಃ":
            keys.append("H")
            prev = "other"
        elif c in DIGITS:
            keys.append(str(DIGITS.index(c)))
            prev = "other"
        elif c in RALT:
            keys.append(RALT[c])
            prev = "other"
        elif c in ESCAPABLE:
            keys.append("\\" + c)
            prev = "other"
        elif c in PASSTHROUGH:
            keys.append(c)
            prev = "other"
        else:
            return None
        i += 1
    return "".join(keys)
