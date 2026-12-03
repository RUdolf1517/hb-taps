# Homebrew tap

Install [tzim](https://github.com/RUdolf1517/tzim) (lossless file optimization)
and [tafas](https://github.com/RUdolf1517/tafas) (video downloads) from one tap:

```sh
brew tap RUdolf1517/hb-taps https://github.com/RUdolf1517/hb-taps
brew install RUdolf1517/hb-taps/tzim
brew install RUdolf1517/hb-taps/tafas
```

Update installed tools with `brew update` followed by
`brew upgrade RUdolf1517/hb-taps/tzim` or `brew upgrade RUdolf1517/hb-taps/tafas`.

The app repositories continue to publish their own release artifacts.
Update the matching formula here whenever its app publishes a new release,
using the published tag and archive checksums.
