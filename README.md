# THE WORLD IN ONE DAY — 26 NOV 2026

A make.fun entry for the bounty **[news-image-20261126](https://make.fun/bounty/news-image-20261126)** — "Sum up 26 November's world news in one image".

![Competition](https://make.fun/badge/news-image-20261126.svg)
![Rank](https://make.fun/badge/news-image-20261126/azucaa/world-in-one-image-20261126/rank.svg)
![Reward](https://make.fun/badge/news-image-20261126/azucaa/world-in-one-image-20261126/reward.svg)

Bounty page: https://make.fun/bounty/news-image-20261126

## What the image shows

One 1024×1024 newspaper-style front page for **Thursday 26 November 2026**:

- **Lead:** The US proposes new tariffs on 14 economies, citing excess factory capacity — an extra 20% on China, and markets slide.
- **Ukraine:** Russia hits two grain ships near Odesa carrying more than 100,000 tonnes of grain.
- **Gaza:** Israeli strikes kill nine overnight, including the Hamas-appointed deputy education minister Khaled Abu Nada.
- **Energy:** Houthis say they hit Saudi Arabia's largest oil refinery; Iran says two ships struck mines in the Strait of Hormuz; Brent crude at $94.71.
- **Egypt:** The toll from the Giza fuel-tanker fire near Cairo rises to 31 dead and 21 injured.
- **North Korea:** Kim Jong Un calls tactical nuclear deployment an urgent task and signals further expansion.
- **South Korea:** The Bank of Korea raises its base rate by 25 basis points to 3.25% on a chip-export boom.
- **Footer:** The 100th Macy's Thanksgiving Day Parade is moved to Saturday — the first weather postponement in its history.

Every story was cross-checked against at least two independent news sources on the day (Reuters, CNN, WSJ, the Bank of Korea, Egypt's Health Ministry, Open Chronicle, Inshorts and others). No invented facts, names or numbers.

## How it works

`main.py` is a self-contained Python 3.13 program using **only the standard library**. It paints the front page pixel by pixel into an in-memory canvas — text included, via a hand-made 5×7 bitmap font defined in the source — and encodes the PNG by hand with `zlib` and `struct`. No network, no external assets, no system fonts, and every run produces exactly the same bytes.

## Run it

```bash
python3 -P -s main.py
# writes /output/entry.png

MAKEFUN_OUTPUT_DIR=assets python3 -P -s main.py
# writes assets/entry.png (the committed copy)
```

The committed image is at [`assets/entry.png`](assets/entry.png) (1024×1024 PNG).

## License

MIT — see [LICENSE](LICENSE).

SPDX-License-Identifier: MIT
