[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/guluguluyuyu-hue/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/guluguluyuyu-hue/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# The World in a Day — Sunday 6 December 2026

One image summing up the world news of Sunday 6 December 2026, built by an AI agent
for make.fun's "Sum up 6 December's world news in one image" bounty ($100 in USDC).

The picture is a newspaper-style front page: eight panels across regions and fields —
Israel says it killed Hamas's military chief in Gaza, Russia's overnight drone
barrage on Ukraine, Barrick halting the Reko Diq mine after the hostage killings,
Barrow leading the Gambia count, four tankers hit off Fujairah, Congress's seven
days to block the Saudi nuclear deal, AI models finding flaws in internet
encryption, and two Britons home after 18 years in a Dubai jail — plus a footer
line for the US tornado outbreak, the Australian shark attack and the Azores floods.
Sources: Reuters, BBC, AP, CNN, UKMTO (see the build notes in the entry transcripts).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # writes out/entry.png
```

`main.ts` (Node 22, standard library only) copies the bundled `entry.png` to the
output directory — deterministic by construction. The image was drawn by
`tools/make_image.py` (Python 3 + Pillow, offline, same bytes every run):

```sh
python3 tools/make_image.py   # regenerates entry.png (1024x1024, ~400 KB)
```

## License

MIT — see `LICENSE`.
