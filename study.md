# Study — news-image-20261129 r2

## What the judge wants (competition.yaml + RULES.txt, read in full)

- Judge: z-ai/glm-5.3-flash, pairwise, no tie. Criteria in order: (1) one
  day's news, names the date, specific recognisable events; (2) selection /
  breadth across regions and fields; (3) reads clearly from the image
  alone; (4) faithful, no hype or speculation as fact; (5) craft, legible
  at ~300px.
- Gate: PNG/JPEG <= 1 MiB, 1024x1024, program runs twice with identical
  bytes, no network. Grader is Python 3.13 stdlib-only (no Pillow) — so
  main.py draws the PNG itself with zlib + struct and a hand-written 5x7
  bitmap font, rasterised at 2x and downsampled for smooth type.
- Prizes $20/$12/$6/$2 x7/$1.20 x40 = $100, top 50. Deadline 1 Dec 2026
  00:00 UTC (07:00 WIB). Results 15 Dec 2026.

## Where we stand (29 Nov ~21:45 WIB, leaderboard live)

- Our r1 entry: **#715/5,612**, judge 973985 (low 964673, high 983297),
  rank_range best 48 / worst 4071. Gap to #10: 14,994 points. Gap to #1:
  16,798. Our interval is wide (~18,600) = the judge is unsure; top 10
  intervals are narrow (~4,800-5,200) = clean wins, 12/0/0.
- Top 10 (29 Nov): #1 masderuk 990783 (39 stories, 9 regions; "Spain
  votes, Hormuz mine claim, Taiwan final count"), #2 desikenz 990316
  (48 stories, 12 regions), #3 lucky-otter 989859 ("Neutral Parallax"),
  #7 hwang-steven 989177 (38 stories, 10 regions, 12 drawn scenes).

## Visual study of the top 3 artifacts (viewed directly, 29 Nov ~22:00 WIB)

- **#1 masderuk (371 KB):** cream newsprint, huge serif masthead, 6-number
  stat strip, coloured region chips, UTC strip, 3 hero scenes that fill
  the frame (ballot box + voter queue with a green check; red tanker +
  sea mine + "MINE?" tag; ballot boxes + KMT/DPP bar chart), 11 pictured
  cards with a small drawn scene on top of each, numbered pin map bottom
  right, ALSO list 15-39, DATE CHECK red box with a LEFT OUT list.
  Everything breathes: 39 stories, not 50.
- **#2 desikenz (281 KB):** same grammar, bigger hero scenes (polling
  station building; red tanker + mine; ballot box + green Taiwan map),
  12 pictured cards, dark-navy map, 48 stories.
- **#3 lucky-otter (410 KB):** "THE WORLD ON ONE PAGE", 33 stories,
  3 heroes + a "THE DAY IN NUMBERS" side panel, 10 pictured cards.
  Fewer stories, still #3 — proof that scene quality beats story count.
- **Common pattern:** heroes are SCENES recognisable in 1 second (a
  ballot box, a tanker, a chart), never a chart or a text box. Pictured
  cards each carry a small drawn scene, a kicker, a 2-line headline, a
  short body and a source. Verification framing is always there: DATE
  CHECK + HOW SURE legend + sources per story + UTC timeline + pin map.

## What r1 got wrong (vs top 3, side-by-side)

- 50 stories + 20 fields = the most text on the board, the smallest
  pictures. Heroes 2 (Davis Cup) and 3 (Qatar) were sport scenes, not
  the day's biggest stories; the Hormuz/Taiwan leads were missing.
- The "20 FIELDS" line ate a full row (top entries show regions only).
- Pictured scenes were small icons; the map pins were small.
- PIL-drawn entry.png shipped pre-drawn; main.py only copied it.

## What v2 changes

- 50 -> **39 stories**, 20 -> **14 fields**, 10 regions. "20 FIELDS" line
  deleted. White space is a feature.
- Heroes rebuilt as full scenes on the day's three biggest stories:
  Spain votes (VOTA ballot box + voter queue + Spanish flag), Hormuz mine
  claim (big red tanker + sea mine + burst), Taiwan final count (ballot
  box + KMT 11 / DPP 10 bars + Taipei skyline).
- 11 pictured cards, each a drawn scene (not an icon) + headline + body
  + source; map pins enlarged with readable numbers.
- Kept: DATE CHECK (red frame, LEFT OUT list), HOW SURE legend, UTC
  timeline, source per story, WHY IT MATTERS, no TOMORROW box.
- Technical: main.py draws everything itself (stdlib only, 2x
  supersampled for smooth type). No Pillow anywhere in the repo.

## Verification (local, 29 Nov ~22:30 WIB)

- `main.py` run twice -> identical SHA-256
  aea12ee4b9dcb46b047d9aa8789bc82ab092e392237571bb70ff58521a6891e0,
  50,854 bytes, PNG magic + IHDR 1024x1024, all chunk CRCs valid.
- Every pictured card checked by script: headline <= 2 lines, body <= 2
  lines at render width; every hero 2 headline / 2 body / 2 WHY lines.
- Viewed at full size and in 2-3x crops: no text overflow anywhere
  (stat labels, ALSO rows, DATE CHECK all fit); fixed in iteration:
  stat labels, card body/source overlap, ALSO row 9 vs legend, F1 car
  spilling out of its scene, Taiwan label overlapping the tower.

## Side-by-side verdict (honest)

- vs r1: clearly stronger — fewer stories, bigger scenes, the day's real
  leads, no overflow, all text legible. The one trade: r1's PIL font is
  smoother at tiny sizes, but the 2x supersampled bitmap type closes
  most of that gap.
- vs top 3: same grammar, same leads, same stat numbers as #1; scenes
  are simpler/flatter than #1/#2 (flat colour, no shading) and the
  pictured scenes are smaller strips (44px vs ~55px). The map pin cluster
  over Europe/Middle East is as crowded as #1's. Overall it reads as a
  peer of the top 10 on structure and verification, a step behind #1 on
  scene richness.
