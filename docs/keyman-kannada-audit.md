# Kannada keyboards in Keyman (22 November 2026)

Checked against `keymanapp/keyboards` at `c9a2da84d` and the Keyman search API. None of them implements the KGP layout.

| Keyboard | Version, updated | Platforms | What it is | KGP? |
|---|---|---|---|---|
| `basic_kbdinkan` (Kannada Basic) | 1.1, 2019-11-11 | all, with touch | Import of the Windows Kannada keyboard (KBDINKAN.DLL), the Inscript layout | No |
| `nlci_kannada_winscript` | 2.2, 2025-05-15 | all, with touch | NLCI's own phonetic layout from 1988, with `q` for ತ, `t` for ಟ, `x` for the virama, `X` for ZWNJ | No: different keys for half the consonants |
| `optitrans_kannada_sanskrit` | 1.0, 2026-10-15 | all, with touch | ITRANS-style transliteration for Kannada and Sanskrit (`saMskRta`) | No: transliteration, consonants carry a virama until a vowel follows |
| `kannada_baraha_ime` | 1.0, 2026-11-06 | desktop and web only | Baraha transliteration (`kannaDa`), no touch layout | No: transliteration |
| `isis_kannada`, `isis` | 2.0.x, 2023 | legacy, freeware | ISIS layouts, binary only | No |
| `kannada`, `kannada_kab`, `kbdinkan` | legacy | deprecated | Replaced by `basic_kbdinkan` | No |

What KGP typists need and none of these give:

- The KGP key positions: `q` ಟ, `w` ಡ, `t` ತ, `x` ಷ, `z` ಞ, `Z` ಙ, `Y` ಐ, `V` ಔ.
- `f` as the ottakshara key, with `ff` for a visible virama.
- `F` for ZWJ, so ರ can join without becoming an arkavattu.
- `X` for the variant letters: ಱ, ೞ, ಽ, ೠ, the nukta letters.
- Kannada digits on the number row.
- A phone layout with the same positions, which Gboard and the Samsung keyboard do not offer.
