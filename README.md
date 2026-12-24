# Good Ripple ☀️

Only good things happening in the world — with receipts.

A morning feed of real, sourced positive stories. No doom, no engagement bait,
no invented positivity: every card keeps the publisher's own headline and links
straight to the original source. No account needed to read it, mobile-friendly.

**Live:** https://atahucu-ctrl.github.io/good-ripple/
**Built for:** [POIDH bounty #1627](https://poidh.borodutch.com/base/bounty/1627)

## How it stays fresh after the bounty

On every visit the page re-runs discovery live in the browser; the same logic in `scripts/fetch_stories.py` rebuilds the bundled snapshot, which:

1. Pulls fresh stories from Good News Network, Reasons to be Cheerful and Happy Eco News (RSS).
2. Rejects doom-framed / engagement-bait headlines in the open (the count is shown on the site).
3. Deduplicates, categorizes (Planet / Science / Kindness / Health / Achievement), sorts by date.
4. Writes `data.json`, the snapshot the static page renders before live-merging fresh stories.

## Features

- Today's first ripple hero + category filters + search + shuffle
- Individually shareable story links (`#story=…`)
- "Ripple card" postcard image generator per story (canvas, download & share)
- Contribute a discovery via GitHub issue (source link required)
- Polished OG image referencing POIDH #1627, link back to the bounty on-site

MIT licensed.
