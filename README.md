# Homebrew tap

One tap for [tzim](https://github.com/RUdolf1517/tzim),
[pi-clock](https://github.com/RUdolf1517/pi-clock),
[tafas](https://github.com/RUdolf1517/tafas),
[tummler](https://github.com/RUdolf1517/tummler), and
[beer-rs](https://github.com/RUdolf1517/beer-rs).

```sh
brew tap RUdolf1517/hb-taps https://github.com/RUdolf1517/hb-taps
brew install RUdolf1517/hb-taps/tzim
brew install RUdolf1517/hb-taps/pi-clock
brew install RUdolf1517/hb-taps/tafas
brew install RUdolf1517/hb-taps/tummler
brew install RUdolf1517/hb-taps/beer-rs
```

If you previously installed a tool from its own tap and want to switch,
add the shared tap first, then run `brew reinstall RUdolf1517/hb-taps/<tool>`.
The old taps are not removed by this setup.

## Updating formulas

The [Sync Homebrew formulas](https://github.com/RUdolf1517/hb-taps/actions/workflows/sync-formulas.yml)
workflow checks for updates hourly. You can also run it from the Actions tab.
It verifies the published archive URLs and SHA-256 digests for pi-clock, tafas, tummler,
and tzim, and checks the Cargo version and records the source archive SHA-256
for new beer-rs releases. It commits verified changes to `main`.

To check or apply updates locally, use Python 3.11 or newer and an authenticated
GitHub CLI.

```sh
python3 scripts/sync-formulas.py
python3 scripts/sync-formulas.py --write
```
