# The World Today — Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/mikonico20001215-commits/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/mikonico20001215-commits/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

An entry for the make.fun bounty
[Sum up 27 November's world news in one image](https://make.fun/bounty/news-image-20261127).
The program writes one 1024×1024 newspaper front page — **"The World Today"** —
summing up Friday 27 November 2026 in six stories plus a wire ticker.

## How it works

`main.ts` (Node 22, standard library only, no network) reads the pre-rendered
front page `entry.png` from beside itself, validates it is a whole PNG —
correct signature, IHDR dimensions exactly 1024×1024, 8-bit RGB/RGBA,
every chunk's CRC verified, ending at a valid IEND with no trailing bytes,
and at most 1 MiB — then writes it byte-for-byte to `/output/entry.png`
(or `$MAKEFUN_OUTPUT_DIR/entry.png` when set, for local testing), reads the
copy back, and refuses to report success if it differs. Two runs write
identical bytes.

The image itself was drawn fresh for this entry with a small Python/Pillow
generator (`gen.py`) kept in this repository; every story below was checked
against live reporting on 27 November 2026.

## The six stories

1. **Storms darken Thanksgiving across America** — Fierce storms cut power
   to more than 900,000 homes and businesses on Thanksgiving Day, flooding
   East Coast towns and forcing the first-ever postponement of New York's
   100th Macy's parade. *Source: Associated Press / Reuters.*
2. **Two Italians killed in Kuwait drone strike** — Two Rheinmetall Italia
   technicians died when drones hit a Kuwaiti air-defence station. Kuwait
   and Italy blame Iran; Tehran denies any role. *Source: Reuters.*
3. **Houthi strike hits Saudi refinery; worker killed** — A projectile hit
   Aramco's Jazan refinery on the Red Sea coast, killing a Nepali worker and
   halting some operations. The Saudi-led coalition blamed the Houthis.
   *Source: Reuters / Saudi Energy Ministry.*
4. **EU summit ends with no budget deal** — After 12 hours of talks, EU
   leaders failed to agree the 2028–2034 budget. Twenty-four states backed a
   €45bn Ukraine loan for 2027; a decision is due in December.
   *Source: Reuters.*
5. **Ebola outbreak passes 12,000 cases** — Eastern Congo's Ebola outbreak
   has topped 12,021 cases — nearly half fatal — the fastest-growing on
   record, as fighting forces some responders to evacuate.
   *Source: Associated Press.*
6. **China stocks post best day in two years** — Shanghai jumped 4.2% and
   the CSI 300 rose 3.7% after Beijing pledged stronger state support for
   markets; the tech-heavy STAR 50 surged 15%. *Source: Reuters.*

Wire ticker: Israeli strikes kill 8 in Gaza (AP); New Zealand's parliament
left deadlocked 65–65 after the final count; UK net migration falls to
77,000, the lowest since 1997.

## Run it locally

```sh
MAKEFUN_OUTPUT_DIR=out node main.ts   # writes out/entry.png
```

## License

MIT — see [LICENSE](LICENSE).
