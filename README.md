# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/0xsolsepatu/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/0xsolsepatu/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Entry for make.fun `news-image-20261203` ($100, 50 paid places, entries close Fri 5 Dec 2026 07:00 WIB): a program that draws one image summing up the world's news of Thursday 3 December 2026.

## The image

"THE WORLD IN ONE DAY" newspaper front page, 1024x1024 PNG — navy masthead, 45 stories across 10 regions, every story first reported today. Lead stories: Kim in Beijing; boat disaster; Kyiv embassy hit; space weapon; Epstein files; India's big vote; LA under water; MSF staff killed. Plus 34 more stories: EU boards a Russian shadow-fleet ship; NATO says Russia pushes the war into cities; Ukraine retakes 875 sq km and 37 villages; Sensex -852 to 83,630 and Brent over $96; Schumer keeps the Senate Democrat lead; Canada hit by a suspected AI cyberattack; OpenAI countersues Apple; NASA grows fruit in space-like chambers; MLB lockout begins; UK Parliament bans smart glasses; DR Congo halts cobalt exports; dire-wolf pups Baer and Ghost announced.

## How it works

`main.py` (Python 3, standard library only) draws the front page from scratch — a 5x7 bitmap font, hand-drawn scenes, a world map and a UTC timeline — with no network, no clock and no randomness, and writes `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`). Deterministic: two runs write byte-identical files.

## Run it

```sh
python3 main.py
```

---

Entered on [make.fun](https://make.fun/?ref=r4c0y56z&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards
