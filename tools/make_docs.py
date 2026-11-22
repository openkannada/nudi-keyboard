#!/usr/bin/env python3
"""Writes the keyboard's help page (source/help/kannada_kgp.php) and welcome page
(source/welcome.htm) from one table of keys.

    python3 tools/make_docs.py
"""

from html import escape
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "kannada_kgp" / "source"

INTRO = [
    "Kannada KGP (Nudi) types Kannada on the Kannada Ganaka Parishat (KGP) phonetic layout, the "
    "standard layout of the Government of Karnataka and of the Nudi software. If you learned to type "
    "Kannada on Nudi, your fingers already know this keyboard.",
    "Type a consonant, then a vowel key for its vowel sign: <kbd>k</kbd> <kbd>A</kbd> types ಕಾ. "
    "Press <kbd>f</kbd> after a consonant to join it to the next one: <kbd>k</kbd> <kbd>n</kbd> "
    "<kbd>f</kbd> <kbd>n</kbd> <kbd>w</kbd> types ಕನ್ನಡ.",
]

VOWELS = [
    ("a", "ಅ", ""), ("A", "ಆ", "ಾ"), ("i", "ಇ", "ಿ"), ("I", "ಈ", "ೀ"), ("u", "ಉ", "ು"),
    ("U", "ಊ", "ೂ"), ("R", "ಋ", "ೃ"), ("e", "ಎ", "ೆ"), ("E", "ಏ", "ೇ"), ("Y", "ಐ", "ೈ"),
    ("o", "ಒ", "ೊ"), ("O", "ಓ", "ೋ"), ("V", "ಔ", "ೌ"), ("M", "ಂ", ""), ("H", "ಃ", ""),
]
CONSONANTS = [
    ("k K g G Z", "ಕ ಖ ಗ ಘ ಙ"), ("c C j J z", "ಚ ಛ ಜ ಝ ಞ"), ("q Q w W N", "ಟ ಠ ಡ ಢ ಣ"),
    ("t T d D n", "ತ ಥ ದ ಧ ನ"), ("p P b B m", "ಪ ಫ ಬ ಭ ಮ"), ("y r l v S x s h L", "ಯ ರ ಲ ವ ಶ ಷ ಸ ಹ ಳ"),
]
SPECIAL = [
    ("k f", "ಕ್", "virama"),
    ("k f x", "ಕ್ಷ", "f joins the next consonant (ottakshara)"),
    ("n f f n", "ನ್‌ನ", "a second f keeps the virama visible (ZWNJ)"),
    ("A r F y", "ಆರ‍್ಯ", "F after ರ joins it without an arkavattu (ZWJ)"),
    ("s h F A", "ಸಹಆ", "F before a vowel key types the vowel letter, not its sign"),
    ("A f y", "ಆ್ಯ", "f after ಅ or ಆ, for the vowel of English words (ಆ್ಯಪಲ್)"),
    ("r X", "ಱ", "X types the variant of the letter before it"),
    ("L X", "ೞ", ""),
    ("j X", "ಜ಼", "X after a consonant adds the nukta: ಕ಼ ಖ಼ ಗ಼ ಜ಼ ಡ಼ ಫ಼ ..."),
    ("s X", "ಽ", "avagraha; a second X types ಸ಼"),
    ("n f X", "ೝ", "nakaara pollu"),
    ("R X", "ೠ", "then ಌ, then ೡ with more X"),
    ("k R X", "ಕೄ", "then ೢ, then ೣ with more X"),
    ("M X", "ಁ", "candrabindu; a second X types ಀ"),
    ("H X", "ೱ", "jihvamuliya; a second X types ೲ"),
    ("Right Alt+M", "ೳ", "Option+M on a Mac"),
    ("Right Alt+O", "಄", ""),
    ("Right Alt+.", "।", "Right Alt+Shift+. types ॥"),
    ("1 2 3", "೧೨೩", "digits are Kannada"),
    ("\\ 1", "1", "a backslash before a letter or digit types it in English"),
]

TOUCH = (
    "On a phone or tablet the keys sit where KGP puts them, with the English key letter in the "
    "corner. Press and hold a key for its Shift letter and the rarer letters: ಕ gives ಖ ಕ಼ ಖ಼, "
    "ಮ gives ಂ ಁ ಀ ೳ, ನ gives ಣ ೝ, ರ gives ಱ ಋ, ಲ gives ಳ ೞ, and ◌್ gives the ZWJ key. Tap ◌್ "
    "twice to keep a virama visible. Hold a digit for its English digit."
)


def keys(s):
    return " ".join(f"<kbd>{escape(k)}</kbd>" for k in s.split(" ")) if not s.startswith("Right") else f"<kbd>{escape(s)}</kbd>"


def body():
    out = [f"<p>{p}</p>" for p in INTRO]
    out.append("<h2>Vowels</h2>")
    out.append('<table class="inputSequences"><thead><tr><th>Key</th><th>Letter</th><th>Sign after a consonant</th></tr></thead><tbody>')
    out += [f"<tr><td>{keys(k)}</td><td><samp>{v}</samp></td><td><samp>{'ಕ' + s if s else ''}</samp></td></tr>" for k, v, s in VOWELS]
    out.append("</tbody></table>")
    out.append("<h2>Consonants</h2>")
    out.append('<table class="inputSequences"><thead><tr><th>Keys</th><th>Letters</th></tr></thead><tbody>')
    out += [f"<tr><td>{keys(k)}</td><td><samp>{v}</samp></td></tr>" for k, v in CONSONANTS]
    out.append("</tbody></table>")
    out.append("<h2>Joining letters and rare letters</h2>")
    out.append('<table class="inputSequences"><thead><tr><th>Keys</th><th>Types</th><th></th></tr></thead><tbody>')
    out += [f"<tr><td>{keys(k)}</td><td><samp>{escape(v)}</samp></td><td>{escape(n)}</td></tr>" for k, v, n in SPECIAL]
    out.append("</tbody></table>")
    return "\n".join(out)


STYLE = """samp { font-family: "Noto Sans Kannada", sans-serif; font-size: 140%; }
kbd { color: black; font: 0.9em sans-serif; border: solid 1px grey; background: #eee; margin: 1px; padding: 1px 4px; border-radius: 3px; }
.inputSequences { border-collapse: collapse; }
.inputSequences th, .inputSequences td { padding: 4px 12px; border-bottom: 1px solid #e1edff; text-align: left; }"""


def main():
    help_php = f"""<?php
  $pagename = 'Kannada KGP (Nudi) keyboard help';
  $pagetitle = $pagename;
  $pagestyle = <<<END
{STYLE}
END;
  require_once('header.php');
?>

{body()}

<h2>Desktop layout</h2>
<div id='osk' data-states='default shift rightalt rightalt-shift'></div>

<h2>Phone and tablet layout</h2>
<p>{TOUCH}</p>
<div id='osk-phone' data-states='default shift numeric'></div>
"""
    (SOURCE / "help" / "kannada_kgp.php").write_text(help_php, encoding="utf-8")

    welcome = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Kannada KGP (Nudi)</title>
<style>
body {{ font: 11pt sans-serif; }}
h1, h2 {{ color: #2a4a7a; }}
{STYLE}
</style>
</head>
<body>
<h1>Kannada KGP (Nudi)</h1>
{body()}
<h2>Phones and tablets</h2>
<p>{TOUCH}</p>
</body>
</html>
"""
    (SOURCE / "welcome.htm").write_text(welcome, encoding="utf-8")


if __name__ == "__main__":
    main()
