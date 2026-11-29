# THE WORLD IN ONE DAY — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/azkamahvin88/news-image-20261129-r2-entry/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/azkamahvin88/news-image-20261129-r2-entry/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/downloads/release/python-3130/)

## About

One image that sums up Sunday 29 November 2026: **39 stories, 10 regions,
14 fields** — Spain votes in a snap general election, Iran claims two
tankers struck mines off Hormuz, and Taiwan's final count keeps Taipei
blue lead a broadsheet of the day's news, with three big drawn hero
scenes, 11 pictured stories, a numbered world map, a UTC timeline, a
six-number stat strip, a DATE CHECK box that names the stories left out
because they happened on another day, and a HOW SURE legend.

Every story was verified against a named source on 29 November 2026 (see
`design.md` for the full source list). No result is invented for any event
after the day ended — Spain's result, the Davis Cup winner and the Qatar
winner are all framed as happening *today*, never as decided.

## How it is built

- `main.py` is the entrypoint the grader runs (Python 3.13, standard
  library only — `zlib` + `struct`, no Pillow, no third-party packages).
  It draws `entry.png` (1024×1024, < 1 MiB) itself with a hand-written
  5x7 bitmap font, rasterised at 2x and downsampled for smooth type, and
  writes it to `MAKEFUN_OUTPUT_DIR` (default `/output`). Run it twice
  and the bytes are identical — no timestamps, no randomness, no network.
- `entry.png` in this repo is the reference render from that program.
- `design.md` lists all 39 stories with sources; `study.md` records the
  top-10 study and the side-by-side verdict against the live entry.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, ~51 KB)
```
