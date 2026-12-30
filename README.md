# BIGN

From *big numbers*. Its identifier is `numbers`.

A module for [dotop](https://github.com/GualtieriDev/dotop): the percentage of each graph in large figures. Users install it from the Settings of dotop.

**License:** the code can be read, but not copied or reused: all rights reserved. The module that dotop downloads is free to use with it. See [LICENSE](LICENSE).

Eight styles, chosen in Settings: segments, which is the default, hexagon, mosaic, gems, round, thin, tracks and sunset. Each figure is 3 by 3 cells, or 5 by 5 in the large size, and all of them share between 22 and 37, as the window keeps few. The large size needs room: without it, the normal one is shown. They are drawn by `tools/make-numbers.py`, which writes `src/figures.txt`. To add a style, add it there and to `STYLES` in `src/main.rs`.

Behind them there can be a soft or a strong glow, which dotop draws (`glow`).

The styles need Windows Terminal 1.22 or later, or the classic console of Windows 11. Other windows get a small one in square dots.

```powershell
cargo test
.\try.cmd C:\path\to\dotop.exe
```
See [CONTRIBUTING.md](CONTRIBUTING.md).
