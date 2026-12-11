# JoshPicks standalone site

A static copy of the JoshPicks dashboard (Picks, Suggested, Performance). It has no My Tickets page, so no stakes or bankroll are published. Everything is plain files: `index.html` plus JSON in `data/`. It runs on any static host.

## Host it free on GitHub Pages (no deploy credits)
1. Create a free GitHub account, then a new repository named `joshpicks` (public; free accounts only serve Pages from public repos, so the picks data is viewable by anyone with the link).
2. Upload everything in this folder to the repo (GitHub: Add file, Upload files).
3. Repo Settings, Pages, Source: "Deploy from a branch", branch `main`, folder `/ (root)`. The site appears at `https://<username>.github.io/joshpicks/` in a minute or two.

## Daily update
Replace the five files in `data/` (props, graded, suggested, games, results) and commit. Pages redeploys on its own. Claude produces these files from the nightly routine ("pull today's lines", "grade last night", "update results"). `data/props.json` also feeds the injury table.

## Netlify instead?
Works too, but Netlify's free plan allows about 20 deploys a month (15 of 300 credits each), so a daily auto-deploy can exhaust it. Cloudflare Pages has no such cap.

## Notes
- The page reads the files fresh on each load (no caching).
- Impact font is used for the logo text on Mac and Windows; other systems fall back to a similar bold font.
