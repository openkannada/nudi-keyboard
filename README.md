# nudi-keyboard

The KGP (Kannada Ganaka Parishat) keyboard layout, also called the Nudi layout, for [Keyman](https://keyman.com): Windows, macOS, Linux, Android, iOS and the web. KGP is the standard Kannada layout of the Government of Karnataka and the one the Nudi software uses. This repository holds the keyboard source, the tools that write its touch layout and help pages, and its tests.

`kannada_kgp/` is the Keyman project, laid out as `release/k/kannada_kgp` in [keymanapp/keyboards](https://github.com/keymanapp/keyboards).

## The layout

| Keys | Types | |
|---|---|---|
| `k` `A` | ಕಾ | a vowel key after a consonant types its sign |
| `k` `n` `f` `n` `w` | ಕನ್ನಡ | `f` is the virama and joins the next consonant |
| `n` `f` `f` `n` | ನ್‌ನ | `ff` keeps the virama visible (ZWNJ) |
| `A` `r` `F` `y` | ಆರ‍್ಯ | `F` after ರ: ZWJ and virama, no arkavattu |
| `s` `h` `F` `A` | ಸಹಆ | `F` before a vowel key types the vowel letter |
| `r` `X`, `L` `X`, `s` `X` | ಱ, ೞ, ಽ | `X` types the variant of the letter before it |
| `j` `X`, `w` `X` | ಜ಼, ಡ಼ | `X` after a consonant adds the nukta |
| `n` `f` `X` | ೝ | nakaara pollu |
| `R` `X` `X` | ಌ | `X` again goes on: ೠ ಌ ೡ, ೄ ೢ ೣ, ಂ ಁ ಀ, ಃ ೱ ೲ |
| `A` `f` `y` | ಆ್ಯ | for the English vowel in ಆ್ಯಪಲ್ |
| Right Alt + `M`, `O`, `.` | ೳ, ಄, । | Shift adds ॥ |
| `1` `2` | ೧೨ | `\` before a letter or digit types it in English |

The full key table is in [`kannada_kgp/source/welcome.htm`](kannada_kgp/source/welcome.htm). On phones every key sits where KGP puts it, with the rarer letters on long press.

The text the keyboard types is already in the canonical form of the [Open Kannada normalization profile](https://github.com/openkannada/kannadi/blob/main/NORMALIZATION.md): `kannadi normalize` leaves it unchanged.

## Build

Install the Keyman compiler (no admin rights needed):

```bash
npm install @keymanapp/kmc@18.0.255
npx kmc build kannada_kgp/source/kannada_kgp.kmn
```

This builds the keyboard without its package. The files are written to `kannada_kgp/source/`.

The package (`.kmp`) also carries Noto Sans Kannada, which it takes from a [keymanapp/keyboards](https://github.com/keymanapp/keyboards) checkout. Copy `kannada_kgp/` to `release/k/` in that checkout and run both commands in its top folder. `npm install` gets the compiler version that repository uses:

```bash
npm install
npx kmc build -W --for-publishing release/k/kannada_kgp/kannada_kgp.kpj
```

The touch layout, the desktop on-screen keyboard and the help pages are generated; edit the scripts, not the output:

```bash
python3 tools/make_touch_layout.py
python3 tools/make_kvks.py
python3 tools/make_docs.py
```

## Tests

`tests/run_tests.py` types key sequences through the real Keyman engines and compares the text:

1. `tests/cases.tsv`: 116 hand-written sequences in Keyman Core, the engine of Keyman for Windows, macOS and Linux.
2. Parity with Wikimedia's [jquery.ime](https://github.com/wikimedia/jquery.ime) KGP rules: every 1 and 2 key sequence, 3 key sequences over the keys with context rules, and seeded random ones. The keyboard must type `kannadi normalize` of what jquery.ime types, except where jquery.ime has no rule and leaves a Latin `X` or `f`. The reference is the rules file with the ZWJ and ZWNJ fix of wikimedia/jquery.ime#876; master is reported too.
3. Normalization: `kannadi normalize` leaves every output unchanged.
4. Round trip (`--words`): words written as KGP keys type back the same word.
5. KeymanWeb (`--keymanweb N`), the engine of Keyman for Android, iOS and the web, in headless Chromium: the cases and N random sequences type the same as in Keyman Core.
6. Touch (`--touch`): `tests/touch-cases.tsv` taps and long-presses the phone layout in KeymanWeb.

`tools/ablate.py` removes each rule in turn and checks that a test then fails.

### Setup

- Keyman Core: build `core/` of [keymanapp/keyman](https://github.com/keymanapp/keyman) at `stable-18.0` with meson (`meson setup build -Dkeyman_core_tests=false && ninja -C build`), then the driver:

  ```bash
  c++ -std=c++17 -O2 -I$CORE/include -I$CORE/build/include -I$CORE/../common/include \
    tests/core/kgp_core.cpp -L$CORE/build/src -lkeymancore -Wl,-rpath,$CORE/build/src -o kgp_core
  ```

- `kannadi` from [openkannada/kannadi](https://github.com/openkannada/kannadi) (`cargo build --release -p kannadi-cli`).
- Node 18 or later and `npm install playwright` for the KeymanWeb tests (`npx playwright install chromium`).

`KGP_CORE` and `KANNADI` name the two binaries when they are not on `PATH`.

```bash
python3 tests/run_tests.py --fuzz 50000 --keymanweb 3000 --touch --words words.tsv
```

### Results (22 November 2026)

| Test | Result |
|---|---|
| Cases, Keyman Core | 116/116 |
| Parity with jquery.ime #876 | 57,458 sequences: 51,573 identical, 5,558 where jquery.ime types a Latin X, 327 where it types a Latin f, 0 other differences, also in the keys typed before each X or f |
| Parity with jquery.ime master | the same, plus 645 differences, and 26 in the keys before an X or f, all in sequences with `F`, `ff` or `KX`, the keys #876 changes |
| Normalization | 57,574/57,574 outputs unchanged |
| Round trip, 200,000 most frequent Kannada Wikipedia words | 199,966 typable, all typed back exactly; the other 34 are misspellings or not canonical |
| KeymanWeb 18.0.255 against Keyman Core | 3,116/3,116 identical |
| Touch layout, KeymanWeb | 41/41 |
| Ablation | each of the 98 rules, removed alone, makes a test fail |
| `kmc build -W --for-publishing`, kmc 18.0.235 and 18.0.255 | passes |

## License

MIT, © 2026 The Open Kannada Authors. `tests/jquery-ime/rules/` holds copies of jquery.ime's KGP rules by Aravinda VK and the jquery.ime contributors, which that file offers under GPLv3 or MIT; they are used here under MIT.
