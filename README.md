[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/sunxi123987/makefun-news-image-1204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/sunxi123987/makefun-news-image-1204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# World news of Friday 4 December 2026, in one image

A program that draws a 1024x1024 newspaper-style front page summing up
4 December 2026: Ukraine peace talks in Washington, France and Britain
rallying allies against Russia's shadow fleet, Maria Ressa testifying
at Duterte's Hague trial, exiled opposition leader Gonzalez returning
to Venezuela, bitcoin hitting a two-year low, Senator Warren accusing
Nvidia's chief of lying to Congress, and eurozone inflation easing
to 3.7%.

## How it works

`main.py` uses only the Python standard library. It draws every panel
with a small built-in raster canvas and a 5x7 bitmap font written for
this entry, then writes a deterministic PNG, so two runs produce
identical bytes. No network is used at run time.

## Run

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

This writes `out/entry.png` (1024x1024 PNG, under 1 MiB).

## Entry

Built for the [make.fun news-image-20261204 bounty](https://make.fun/bounty/news-image-20261204) (sum up
4 December's world news in one image). The seven stories, with sources:

1. Trump envoys meet Europe's advisers as Rubio warns the war could
   spread — Reuters
2. Paris rallies allies against Russia's shadow fleet — Euronews
3. Duterte trial hears Nobel laureate Ressa testify — Reuters
4. Exiled opposition leader Gonzalez returns home — BBC
5. Bitcoin hits two-year low on AI encryption fears — BBC
6. Warren: Nvidia chief lied to Congress — TechCrunch
7. Eurozone inflation eases to 3.7% — Reuters

Also noted: the F1 season finale begins in Abu Dhabi, Canada's
Bill C-39 passes the House, and the number of billionaires hits a
record high.
