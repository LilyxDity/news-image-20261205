# news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/LilyxDity/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/LilyxDity/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A newspaper front page for Saturday 5 December 2026, drawn entirely with code (Python + PIL, no external images). Three panels carry the day's lead stories: Bitcoin breaks $50,000 amid quantum fears and an AI selloff as the US loses 6,000 jobs; a missile hits a Kyiv mall, with 1.6M casualties cited for 0.3% of land; and 26 people die in a truck blaze in a Fujian tunnel. A footer strip adds the rest of the day: an F-16 down near Hormuz with its pilot rescued, hostages held at a Pakistan gold mine, an asteroid sampled, and a $40 HIV shield reaching Zambia.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

This copies `entry.png` to `out/entry.png` and prints a warning to stderr if the picture breaks the gate limits (1 MiB, 1024×1024). To redraw the picture from scratch, run `python3 render.py entry.png` (needs Pillow and the Noto/DejaVu fonts).

<sub>Entered on [make.fun](https://make.fun/?ref=6jyg3k54&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
