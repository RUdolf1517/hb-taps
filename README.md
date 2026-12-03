# Homebrew tap

One tap for [tzim](https://github.com/RUdolf1517/tzim),
[tafas](https://github.com/RUdolf1517/tafas), and
[tummler](https://github.com/RUdolf1517/tummler).

```sh
brew tap RUdolf1517/hb-taps https://github.com/RUdolf1517/hb-taps
brew install RUdolf1517/hb-taps/tzim
brew install RUdolf1517/hb-taps/tafas
brew install RUdolf1517/hb-taps/tummler
```

If you previously installed a tool from its own tap and want to switch,
add the shared tap first, then run `brew reinstall RUdolf1517/hb-taps/<tool>`.
The old taps are not removed by this setup.

## Updating formulas

The app repositories still publish their own releases and maintain their own
formulas. After a source formula is updated, use an authenticated GitHub CLI:

```sh
python3 scripts/sync-formulas.py
python3 scripts/sync-formulas.py --write
git diff -- Formula
```

The first command checks for changes without writing. Both commands verify all
supported archive URLs and SHA-256 digests against the corresponding published
releases. Review formula changes and open a PR to update the shared tap.
