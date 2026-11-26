# The World in One Image — 26 November 2026

A make.fun entry for **news-image-20261126** ("Sum up 26 November's world news in one image"), built for [@irdani107](https://make.fun/r/bn71hm0w).

`main.py` is a pure-stdlib Python program (zlib PNG writer, embedded 5x7 bitmap font — no dependencies, no network) that draws a complete broadsheet front page for Thursday 26 November 2026: 40 stories across 7 regions, three leads, seven drawn panels, a UTC wire timeline and a date-check footer. It writes the page to `$MAKEFUN_OUTPUT_DIR/entry.png`.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
# writes /tmp/out/entry.png
```

[![make.fun](https://make.fun/badge.svg)](https://make.fun/bounty/news-image-20261126)
