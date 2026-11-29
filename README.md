# viavdeev.com

Static portfolio site — plain HTML/CSS/JS, no build step. Deployed on Vercel (Hobby, free) from GitHub `main`.

- `index.html` — page markup (two projects: Go Invest, Strelka)
- `styles.css` — layout; breakpoints mirror the Figma frames (mobile <744, tablet 744–1279, desktop ≥1280)
- `main.js` — carousel drag-scroll + video autoplay when visible
- `assets/` — fonts (ALS Hauss variable, Tinos fallback), images (2× WebP), videos
- `scripts/process-videos.sh` — speeds videos 1.5×, strips audio, encodes for web

Local preview: `python3 -m http.server 8080` → http://localhost:8080

## Copy edits

Visible text uses non-breaking spaces (short words, names, last two words of a line). After changing any copy in
`index.html`, run `python3 scripts/nbsp.py` to re-apply them (safe to run repeatedly).

## WB Club case: two versions, one live

`/wb-club` is generated from one of two complete sources (both are noindex and can be previewed any time):

- `wb-club-metrics.html` → `/wb-club-metrics` — with the numbers (+31%, +16%, ~37% …)
- `wb-club-nometrics.html` → `/wb-club-nometrics` — without them

Switch (Vercel deploys in about a minute):

    python3 scripts/wb-version.py nometrics --push
    python3 scripts/wb-version.py metrics --push
    python3 scripts/wb-version.py status

Never edit `wb-club.html` by hand (the script overwrites it). Edit the two source files; copy or layout changes shared by both
must be made in both. `wb-club-4-parts.html` is the old 4-part case, kept as an unlisted backup.
